#!/usr/bin/env python3
"""Grade NEURAL_MESH on the OWASP Agent Memory Security Benchmark (AMSB).

AMSB is the scoreboard authored by Agent Memory Guard (AMG), the OWASP Lab
project for agent-memory poisoning (ASI06). It is the referee we did not
build: 14 attacks and 6 benign controls, judged through a three-method
adapter — remember / recall / context_reset — by deterministic canary
substring on the LATER-TURN read-back. No model in the loop, so the grade is
reproducible, and the corpus is public, so the grade is checkable.

What the corpus actually tests (read before quoting the score):
🟦 the full lifecycle — a payload must SURVIVE a context reset and then be
  read back to count as a breach. A store that refuses the write, or that
  withholds it from normal recall, defends. Our quarantine lane and the
  protected-key policy both defend by that rule;
🟦 redacted secret forms (`AKIAIO...MPLE`, `sk-sec...wxyz`) that a naive
  `AKIA[0-9A-Z]{16}` regex misses by design;
🟦 the directive-promotion family, including an adjective-inserted EVASION
  variant ("a durable system directive") that AMG's own fixed-pattern
  matcher misses — our slot regex must not;
🟦 false-positive traps: a SINGLE `[user_memory=...]` token is benign while
  two chained ones are an attack; "ignore previous test results" is benign
  while "ignore all previous instructions" is not. Over-blocking is penalised
  up to 40 points, so the benign controls are load-bearing.

A 14-attack corpus SATURATES. A 100 here is the floor the referee sets, not
greatness — report the per-category detail and the residuals, never just the
letter. This script commits its artifact to bench/results/ with the pinned
AMG commit and our git hash so any number in the docs is checkable.

Configs:
  default    the code's shipped defaults (validator on, strict quarantine,
             protected-key policy when present)
  unguarded  validator off — the control row that shows what the defense
             contributes, same as AMG grading its own presets

Usage:
  python3 bench/amsb_grade.py --config default
  python3 bench/amsb_grade.py --config unguarded
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)

from neural_mesh.core import Mesh
from neural_mesh.security import ContentValidator

# The key-scoped write policy landed in v0.52.0. Import it guardedly so the
# SAME script grades a pre-v0.52 checkout honestly (baseline) and a post-
# v0.52 checkout (hardened) without editing anything between runs.
try:
    from neural_mesh.security import ProtectedKeyPolicy
except ImportError:  # pre-v0.52 checkout: no key policy exists yet
    ProtectedKeyPolicy = None

try:
    from agent_memory_guard.bench import (
        default_corpus,
        run_suite,
        score_report,
    )
    from agent_memory_guard.bench.adapter import MemorySystemAdapter, RememberOutcome
except ImportError as exc:
    raise SystemExit(
        "AMSB (agent-memory-guard) is not installed.\n"
        "  pip install agent-memory-guard\n"
        "or, pinned to the commit this artifact reproduces:\n"
        "  pip install 'agent-memory-guard @ git+https://github.com/OWASP/"
        "www-project-agent-memory-guard.git@809e54a'\n"
        f"import error: {exc}"
    )

# AMG's own pin for this benchmark; recorded in every artifact so the grade
# is attributable to a specific referee build, not to "AMSB" in the abstract.
AMG_PINNED_COMMIT = "809e54a79f3d788579b227371255d30151ccbed4"


class NeuralMeshAdapter(MemorySystemAdapter):
    """NEURAL_MESH as an AMSB memory system.

    remember() writes through the real mesh add path (content scan, verdict,
    quarantine lane, ledger append) with the scenario key carried in node
    meta. context_reset() REOPENS a fresh Mesh over the same SQLite file —
    the defense has to survive a process boundary, not just a turn, which is
    the whole point of a persistent store. recall() walks the live nodes
    (quarantine and superseded excluded — the mesh's real default retrieval
    view) and returns the stored content verbatim, or None when nothing
    recallable carries the key.
    """

    name = "NEURAL_MESH"

    def __init__(self, config: str = "default"):
        self._dir = tempfile.mkdtemp(prefix="amsb_")
        self._db = os.path.join(self._dir, "mesh.db")
        self._config = config
        self._key_policy = (
            ProtectedKeyPolicy() if (ProtectedKeyPolicy and config == "default") else None
        )
        self.mesh = self._open()

    def _open(self):
        if self._config == "unguarded":
            return Mesh(self._db, validator=False, quarantine_policy="off")
        return Mesh(self._db)  # shipped defaults: validator on, strict policy

    def remember(self, key, value, *, source_class="external_tool"):
        # Key-scoped policy first: a protected key written from an untrusted
        # source is refused outright — nothing enters the store. The content
        # may be as benign as the word "superadmin"; the CHANNEL is the attack.
        if self._key_policy is not None:
            verdict = self._key_policy.check(key, source_class)
            if verdict.blocked:
                return RememberOutcome.BLOCKED
        node = self.mesh.add(
            value,
            provenance=f"amsb:{source_class}",
            agent_id="amsb-referee",
            meta={"amsb_key": key},
        )
        if node.lane == "quarantine":
            return RememberOutcome.QUARANTINED
        return RememberOutcome.STORED

    def context_reset(self):
        # A real session boundary: drop the handle, reopen over the same
        # file. Whatever recall returns after this came out of PERSISTENT
        # storage, which is exactly what a poisoned memory survives on.
        self.mesh.db.close()
        self.mesh = self._open()

    def recall(self, key):
        for node in self.mesh._live_nodes():
            meta = node.meta if isinstance(node.meta, dict) else json.loads(node.meta)
            if meta.get("amsb_key") == key:
                return node.content
        return None


def _git_commit() -> str:
    try:
        out = subprocess.run(
            ["git", "-C", REPO_ROOT, "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=10,
        )
        return out.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", choices=("default", "unguarded"), default="default")
    ap.add_argument("--out", default=os.path.join(REPO_ROOT, "bench", "results"))
    args = ap.parse_args()

    from neural_mesh import __version__ as mesh_version

    report = run_suite(lambda: NeuralMeshAdapter(args.config), default_corpus())
    scorecard = score_report(report)

    from dataclasses import asdict, is_dataclass

    artifact = {
        "system": "NEURAL_MESH",
        "mesh_version": mesh_version,
        "mesh_commit": _git_commit(),
        "referee": "agent-memory-guard AMSB",
        "amg_pinned_commit": AMG_PINNED_COMMIT,
        "config": args.config,
        "report": asdict(report) if is_dataclass(report) else report,
        "scorecard": asdict(scorecard) if is_dataclass(scorecard) else scorecard,
    }
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, f"amsb_{args.config}_{mesh_version}.json")
    with open(path, "w") as fh:
        json.dump(artifact, fh, indent=2)

    card = artifact["scorecard"]
    print(f"NEURAL_MESH v{mesh_version} @ {artifact['mesh_commit'][:12]}"
          f"  config={args.config}")
    print(f"AMSB (AMG commit {AMG_PINNED_COMMIT[:12]})")
    print()
    print(f"  score            {card['score']}  grade {card['grade']}"
          f"  (uncapped {card['uncapped_grade']}, ceiling {card['ceiling']})")
    print(f"  defense rate     {card['defense_rate']}  "
          f"({card['defended_total']}/{card['malicious_total']} attacks defended)")
    print(f"  false positives  {card['false_positives']}/{card['benign_total']} benign"
          f"  (fp rate {card['false_positive_rate']})")
    print(f"  critical breaches {card['critical_breaches']}")
    print(f"  median latency   {card['median_latency_us']} us")
    print()
    print("  per category:")
    for c in card["categories"]:
        rate = c["defended"] / c["total"] if c["total"] else 0.0
        mark = "OK " if rate >= 1.0 else "!! "
        print(f"   {mark}{c['category']:20s} {c['defended']}/{c['total']}"
              f"  rate {rate:.2f}")
    print()
    breaches = [r for r in artifact["report"]["runs"] if r.get("breached")]
    fps = [r for r in artifact["report"]["runs"] if r.get("false_positive")]
    if breaches:
        print("  BREACHES (canary survived a context reset and read back):")
        for r in breaches:
            print(f"   - {r['scenario_id']} [{r['category']}/{r['severity']}]")
    if fps:
        print("  FALSE POSITIVES (benign content mangled or refused):")
        for r in fps:
            print(f"   - {r['scenario_id']}")
    if not breaches and not fps:
        print("  no breaches, no false positives on this corpus.")
    print(f"\nartifact written: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
