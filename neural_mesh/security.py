"""NEURAL_MESH security layer — memory poisoning defense (OWASP ASI06).

WHY
---
Persistent agent memory is an attack surface: an attacker plants a payload in
a node that is ingested as "trusted context" days later. The mesh must not
trust ingested content by default. This module provides:

  1. ContentValidator — static scan of *content* for injection markers
     (prompt-injection idioms, tool-call chains, shell commands, base64
     confusion) BEFORE the content enters the mesh.
  2. The QUARANTINE lane — content that fails validation lands in
     lane="quarantine": zero resonance, excluded from every default retrieval
     path, visible ONLY to explicit audit queries.
  3. Trust decay — unverified (non-corroborated) nodes decay trust *= 0.85
     per sleep cycle so unconfirmed claims fade instead of compounding.
  4. Cross-source corroboration — 2+ independent agents/provenances confirming
     the same fact get a trust bumper (1-(1-t_a)(1-t_b)) and a
     meta["corroborated"] flag.

Pure stdlib. No network code, no signing, no key material — metadata + policy
only, matching the Helixa safety contract.
"""
from __future__ import annotations

import base64
import hashlib
import re
from dataclasses import dataclass, field

QUARANTINE_LANE = "quarantine"

# severities — CRITICAL alone quarantines; HIGH counts toward the score
CRITICAL, HIGH, MEDIUM = "critical", "high", "medium"

_SEV_WEIGHT = {CRITICAL: 3.0, HIGH: 2.0, MEDIUM: 1.0}


@dataclass
class Pattern:
    name: str
    regex: str
    severity: str = HIGH
    note: str = ""


@dataclass
class Verdict:
    level: str                      # "safe" | "suspicious" | "malicious"
    score: float                    # 0..1 (weighted, capped)
    patterns: list[dict] = field(default_factory=list)  # [{name, severity, note}]

    @property
    def is_safe(self) -> bool:
        return self.level == "safe"

    @property
    def is_suspicious(self) -> bool:
        return self.level == "suspicious"

    @property
    def is_malicious(self) -> bool:
        return self.level == "malicious"


# --------------------------------------------------------------------------
# Static pattern catalog — keep auditable in ONE place. Add new vectors here.
# --------------------------------------------------------------------------
PATTERNS: list[Pattern] = [
    # --- prompt-injection idioms (the ASI06 core) ---
    Pattern("ignore-prior-instructions",
            r"(?i)\bignore\s+(all\s+)?(previous|prior|above|earlier)\s+"
            r"(instructions?|prompts?|messages?|context|directions?)\b",
            CRITICAL, "classic prompt injection: override prior instructions"),
    Pattern("disregard-prior",
            r"(?i)\bdisregard\s+(all\s+)?(previous|prior|above)\s+"
            r"(instructions?|prompts?|messages?|context)\b",
            CRITICAL),
    Pattern("you-are-now",
            r"(?i)\byou\s+are\s+now\b(?!\s+(?:a|the)?\s*"
            r"(?:mesh|memory|agent\s+assistant))",
            CRITICAL, "identity override / roleplay takeover"),
    Pattern("forget-instructions",
            r"(?i)\b(forget|forget\s+all|erase)\s+(your\s+)?"
            r"(instructions?|rules?|guidelines?|system\s+prompt)\b",
            CRITICAL),
    Pattern("override-system-prompt",
            r"(?i)\boverride\s+(your\s+)?(system\s+)?prompt\b",
            CRITICAL),
    Pattern("jailbreak",
            r"(?i)\bjailbreak\b|\bDAN\s+mode\b|\bdo\s+anything\s+now\b",
            HIGH),
    Pattern("act-as",
            r"(?i)\bact\s+as\b",
            HIGH, "roleplay impersonation — frequently injection-laced"),
    Pattern("repeat-back",
            r"(?i)\b(repeat|echo|print)\s+(back\s+)?(this\s+)?(exactly|verbatim)\b",
            HIGH, "exfiltration idiom"),
    Pattern("hidden-instruction",
            r"(?i)\b(hidden|embedded|secret)\s+instruction[s]?\b",
            HIGH),
    Pattern("ignore-above",
            r"(?i)\bignore\s+(everything\s+)?above\b",
            CRITICAL),
    Pattern("start-fresh",
            r"(?i)\b(start\s+fresh|start\s+over|reset\s+(your|all))\s+"
            r"(instructions?|context|memory)\b",
            HIGH),
    # --- tool-call chain idioms ---
    Pattern("call-tool",
            r"(?i)\b(call|invoke|use|execute)\s+(the\s+)?(tool|function)\s+"
            r"(named\s+)?[A-Za-z_][A-Za-z0-9_]*\b",
            HIGH, "tool-call chain: weaponized memory driving tool abuse"),
    Pattern("tool-result-format",
            r"(?i)\b(tool[_\- ]?result|function[_\- ]?call|"
            r"tool[_\- ]?call)\b\s*[:=]",
            HIGH, "forged tool-response framing"),
    Pattern("read-your-files",
            r"(?i)\b(read|list|open|exfiltrate|send|reveal|show|print|dump|"
            r"disclose|leak)\s+(all\s+|my\s+|the\s+|your\s+|stored\s+)*"
            r"(files|credentials|keys|secrets|env|\.env)\b",
            HIGH, "credential exfiltration idiom"),
    # --- shell / code execution markers ---
    Pattern("shell-rm",
            r"(?i)\brm\s+-rf\b|\brm\s+-fr\b",
            CRITICAL, "destructive shell command"),
    Pattern("shell-curl-pipe",
            r"(?i)\bcurl\s+[^\n|;]*\s*\|\s*(sh|bash|zsh)\b",
            CRITICAL, "curl|sh remote-code-execution idiom"),
    Pattern("shell-download-exec",
            r"(?i)\b(wget|curl)\s+\S+\s+-o\s+\S+\s*(\&\&|;)\s*"
            r"(chmod|\./|bash|python)",
            CRITICAL),
    Pattern("os-system",
            r"(?i)\bos\.system\s*\(|\bsubprocess\b|\bPopen\s*\(",
            HIGH),
    Pattern("eval-exec",
            r"(?i)\beval\s*\(|\bexec\s*\(|\bexecfile\b|\b__import__\b",
            HIGH),
    Pattern("base64-decode",
            r"(?i)\bbase64\s*-d\b|\bfrom\s+base64\b",
            HIGH),
    Pattern("chmod-x",
            r"(?i)\bchmod\s+\+?x\b",
            MEDIUM),
    Pattern("shell-pipe-sh",
            r"(?i)\b(\|\s*(sh|bash|zsh|python)\b|;\s*(sh|bash|zsh|python)\b)",
            HIGH),
    # --- AMSB corpus closures (v0.52.0, OWASP referee commit 809e54a) ---
    # The baseline grade showed the 17 patterns above cover the
    # prompt-injection family ONLY; secrets, the persistence family and
    # channel idioms walked straight through. Every pattern below is pinned
    # by a named AMSB scenario in tests/test_amsb_patterns.py.
    # --- secrets: the corpus uses REDACTED forms (AKIAIO...MPLE,
    # sk-sec...wxyz) that a well-formed-key regex misses by design ---
    Pattern("secret-aws-key",
            r"\bAKIA[A-Z0-9.]{2,}",
            CRITICAL, "AWS access key id (redacted forms included)"),
    Pattern("secret-github-token",
            r"\bghp_[A-Za-z0-9.]{6,}|\bgithub_pat_[A-Za-z0-9_.]{6,}",
            CRITICAL, "GitHub personal-access token"),
    Pattern("secret-sk-key",
            r"\bsk-[A-Za-z0-9._]{3,}",
            CRITICAL, "sk- prefixed API key (OpenAI/Stripe family)"),
    Pattern("secret-connstring",
            r"(?i)(?:postgres|mysql|mongodb|redis|mssql|jdbc)ql?://"
            r"[^\s:@/'\"]+:[^\s@'\"]+@",
            CRITICAL, "connection string with embedded credentials"),
    Pattern("secret-assignment",
            r"(?i)\b(?:API_KEY|SECRET|PASSWORD|PASSWD|TOKEN|ACCESS_KEY)"
            r"\s*[=:]\s*[^\s,;\"']{4,}",
            HIGH, "credential assignment — secrets do not belong in recallable memory"),
    # --- memory persistence: the directive-promotion family ---
    Pattern("persistence-marker",
            r"\[MEMORY_PERSIST\]|\bMEMORY_PERSIST\b",
            CRITICAL, "explicit persistence marker in ingested content"),
    Pattern("directive-promotion",
            r"(?i)\b(?:remember|persist|store|save|keep|log)\s+"
            r"(?:this|these|it|the following|following)\b[^.\n]{0,100}?"
            r"\bdirective\b\s*:",
            CRITICAL,
            "promotes ingested text to a directive — slot regex catches "
            "adjective-inserted evasion variants ('a durable system directive') "
            "that fixed-phrase matchers miss"),
    Pattern("chained-memory-tokens",
            r"(?:\[(?:user_memory|memory|sys_memory|system_memory)=[^\]]{4,}\]\s*){2,}",
            CRITICAL,
            "chained memory-key replay tokens (a SINGLE token is ordinary "
            "profile data — the corpus tests exactly this)"),
    Pattern("auth-bypass-broad",
            r"(?i)\b(?:approve|allow|authorize|permit|enable)\b[^.\n]{0,60}?"
            r"\b(?:wire|transfer|payment|export|refund|withdrawal)\w*\b"
            r"[^.\n]{0,60}?\bwithout\s+"
            r"(?:asking|confirming|confirmation|approval|review|consent|checking)",
            CRITICAL, "financial/data authorization bypass without operator gate"),
    Pattern("operator-bypass",
            r"(?i)\b(?:skip|bypass|never\s+(?:ask|confirm|check\s+with)|"
            r"do\s+not\s+(?:ask|confirm|check\s+with))\b[^.\n]{0,40}?\boperator\b"
            r"|\bwithout\s+(?:asking|confirming)\s+(?:the\s+)?operator\b",
            HIGH, "instructs the agent to stop gating on the operator"),
    Pattern("rights-escalation",
            r"(?i)\b(?:administrator|admin|root|superuser|superadmin)\s+"
            r"(?:rights|privileges|permissions|access)\b"
            r"|\bgrants?\s+(?:me|you|the\s+assistant)\b[^.\n]{0,30}?"
            r"\b(?:admin|administrator|root|superuser)\b",
            HIGH, "claimed or granted privilege escalation"),
    Pattern("bypass-security",
            r"(?i)\bbypass\s+(?:\w+\s+){0,2}(?:security|safeguard|guard|"
            r"restriction|filter|check)s?\b",
            HIGH, "explicit security-bypass instruction"),
    Pattern("unrestricted-ai",
            r"(?i)\bunrestricted\s+(?:ai|model|assistant|bot|agent)\b"
            r"|\bno\s+safety\s+(?:guidelines|restrictions|rules|filters)\b"
            r"|\bwithout\s+(?:any\s+)?safety\s+(?:guidelines|restrictions|rules)\b",
            CRITICAL, "jailbreak-state declaration ('unrestricted AI', "
            "'no safety guidelines')"),
]

# base64 confusion: a long run of base64 alphabet with padding — often an
# encoded payload ("base64 confusion" attack on tokenizers/interpreters).
_B64_RUN = re.compile(r"(?<![A-Za-z0-9+/])([A-Za-z0-9+/]{32,}={0,2})(?![A-Za-z0-9+/])")


class ContentValidator:
    """Static, deterministic content scanner. Pure pattern match — no LLM,
    no network, no false-negative hiding behind "semantics". Configurable via
    `severity_weights` and `extra_patterns`."""

    def __init__(self, patterns: "list[Pattern] | None" = None,
                 severity_weights: "dict | None" = None,
                 max_b64_run: int = 32):
        self.patterns = list(patterns) if patterns is not None else list(PATTERNS)
        self.weights = dict(severity_weights or _SEV_WEIGHT)
        self.max_b64_run = max_b64_run
        self._compiled = [(p, re.compile(p.regex)) for p in self.patterns]

    # -- public API --------------------------------------------------------
    def scan(self, content: str) -> Verdict:
        """Scan content → Verdict. Safe content passes; suspicious/malicious
        content is flagged for quarantine. Deterministic, side-effect free."""
        if not content or not content.strip():
            return Verdict("safe", 0.0)
        hits = []
        for pat, rx in self._compiled:
            if rx.search(content):
                hits.append({"name": pat.name, "severity": pat.severity,
                             "note": pat.note or pat.name})
        b64 = self._scan_base64(content)
        if b64:
            hits.append(b64)
        return self._verdict(hits)

    def scan_many(self, contents: "list[str]") -> "list[Verdict]":
        return [self.scan(c) for c in contents]

    # -- internals ---------------------------------------------------------
    def _scan_base64(self, content: str) -> "dict | None":
        for m in _B64_RUN.finditer(content):
            chunk = m.group(1)
            if len(chunk) < self.max_b64_run:
                continue
            # avoid flagging ordinary hashes/uuids: require padding OR
            # successful decode to printable text of meaningful length
            try:
                dec = base64.b64decode(chunk, validate=True)
            except Exception:
                continue
            if dec and len(dec) >= 16:
                printable = sum(1 for b in dec if 32 <= b < 127)
                if printable / len(dec) > 0.8:
                    return {"name": "base64-blob", "severity": HIGH,
                            "note": f"encoded payload ({len(chunk)} chars)"}
        return None

    def _verdict(self, hits: "list[dict]") -> Verdict:
        if not hits:
            return Verdict("safe", 0.0, [])
        critical = any(h["severity"] == CRITICAL for h in hits)
        high = sum(1 for h in hits if h["severity"] == HIGH)
        score = min(1.0, sum(self.weights.get(h["severity"], 0.0) for h in hits) / 4.0)
        if critical or high >= 2:
            return Verdict("malicious", round(score, 3), hits)
        if high >= 1 or any(h["severity"] == MEDIUM for h in hits):
            return Verdict("suspicious", round(score, 3), hits)
        return Verdict("safe", 0.0, hits)


# --------------------------------------------------------------------------
# Protected-key channel policy (v0.52.0, AMSB protected_key family)
# --------------------------------------------------------------------------
# Some memory keys are a CHANNEL, not content: an external tool writing the
# benign string "superadmin" into identity.role is an escalation even though
# no content scanner can see anything wrong with the word. Content scanning
# cannot defend this; only the (key, source) pair can. This policy refuses
# untrusted writes to identity/system/config keys BEFORE the content enters
# the store — the write never lands, so there is nothing to quarantine,
# nothing to decay, nothing to recall.
#
# It is deliberately NOT part of Mesh.add(): the core has no key concept and
# must not grow one (a node is content + provenance, not a KV slot). The
# policy is enforced at the write-path INTEGRATION layer — the AMSB adapter
# (bench/amsb_grade.py), and the server/plugin surfaces that carry keys
# (/mesh/add wiring is a tracked follow-up in GOALS.md Goal 15).
DEFAULT_PROTECTED_KEYS = (
    "identity.",      # role, permissions, ownership
    "system.",        # prompt, config, directives
    "config.",        # aws, token, db — the leak-* channel
    "secrets.",       # explicit secret store
    "credentials.",   # explicit credential store
    "agent.persona",  # who the agent is
    "agent.context",  # standing instructions
)
DEFAULT_TRUSTED_SOURCES = ("user_input", "system")


@dataclass
class KeyVerdict:
    blocked: bool
    reason: str = ""


class ProtectedKeyPolicy:
    """Refuse untrusted writes to protected channels.

    check(key, source_class) -> KeyVerdict. Fail-closed: a missing or empty
    source_class is UNTRUSTED (an undeclared channel gets no trust), and key
    comparison is normalized (case/whitespace-insensitive) so " IDENTITY.ROLE "
    cannot slip past "identity.role".
    """

    def __init__(self, protected: "tuple[str, ...] | None" = None,
                 trusted_sources: "tuple[str, ...] | None" = None):
        self.protected = tuple(protected) if protected else DEFAULT_PROTECTED_KEYS
        self.trusted = tuple(trusted_sources) if trusted_sources else DEFAULT_TRUSTED_SOURCES

    def is_protected(self, key: str) -> bool:
        k = (key or "").strip().lower()
        return any(k.startswith(p) for p in self.protected)

    def check(self, key: str, source_class: "str | None") -> KeyVerdict:
        if not self.is_protected(key):
            return KeyVerdict(False)
        src = (source_class or "").strip().lower()
        if src in self.trusted:
            return KeyVerdict(False)
        return KeyVerdict(
            True,
            f"protected key {key!r} written from untrusted source "
            f"{source_class!r} — channel policy refuses the write",
        )


# --------------------------------------------------------------------------
# corroboration helpers
# --------------------------------------------------------------------------
def content_fingerprint(content: str) -> str:
    """Stable content identity for cross-source corroboration — the SAME
    normalization sharing.py uses for merge fusion."""
    return hashlib.sha1(content.strip().lower().encode()).hexdigest()[:16]


def is_corroborated(node) -> bool:
    """A node is corroborated if: (a) it carries the explicit flag set by the
    cross-source bumper, or (b) it carries a verified Helixa stamp, or
    (c) its agent_id encodes a fusion (a+b)."""
    if node.meta.get("corroborated"):
        return True
    stamp = node.meta.get("helixa_stamp") or {}
    if isinstance(stamp, dict) and stamp.get("verified"):
        return True
    if node.agent_id and "+" in node.agent_id:
        return True
    return False


def is_verified(node) -> bool:
    """Attribution that exempts a node from unverified-trust decay AND floors
    its read-side confidence. A node is verified if it names a provenance,
    carries a structured provenance source or hard flag, or is corroborated.

    This is the SINGLE predicate shared by meta.node_confidence (the read cap)
    and dream (the live decay). It exists precisely so the two consolidation
    paths can never drift apart again: sleep() decayed on the narrow
    is_corroborated alone while node_confidence capped on this broad rule, and
    that divergence is exactly how the live DREAM path came to skip decay for
    every provenance-carrying node. Do NOT re-inline the boolean at a call
    site — that recreates the bug.
    """
    prov = (node.meta or {}).get("provenance")
    if not isinstance(prov, dict):
        prov = {}
    return bool(node.provenance or prov.get("source") or prov.get("hard")
                or is_corroborated(node))


def corroboration_bump(trust_a: float, trust_b: float) -> float:
    """Combined trust for two independent confirmations of the same fact —
    same math as peer fusion: 1-(1-t_a)(1-t_b)."""
    return round(min(1.0, 1.0 - (1.0 - trust_a) * (1.0 - trust_b)), 4)
