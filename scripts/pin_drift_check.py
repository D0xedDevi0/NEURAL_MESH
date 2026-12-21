#!/usr/bin/env python3
"""Worker-side identity-registry pin-drift watchdog logic (restored).

Independently re-checks the production agent-identity registry (held on the VPS)
against a PREFIX head pinned in git — the v0.48.0 release record — from a
DIFFERENT host than the registry. See docs/identity-registry.md and
docs/v048-release-verification.md.

Why a PREFIX anchor and not the live head: the registry legitimately GROWS via
authorized binds, so pinning the live head would false-alarm on every new
binding. Instead we (1) require the full registry to be internally authentic —
every signature recovers to its claimed address, the hash chain is unbroken,
genesis matches — and (2) require the first `anchored_prefix_records` records to
hash to the independently-held (git) head. Step (2) is load-bearing: a forged
rebind of a pinned label (attacker rewrites `d0xeddev` -> their address) carries
a VALID self-signature, so internal verification alone passes; only the off-host
pin catches the changed prefix hash. This is commit f87dfbf7's "verify the
anchored prefix against a later export, not just the head."

Read-only: never writes the registry or the pin. FAILS CLOSED on any error
(missing/unreadable/malformed pin, malformed registry, signature/chain/genesis/
prefix mismatch, dropped pinned records) so a compromise cannot switch the check
off by deleting or corrupting its inputs.

The engine is loaded by FILE PATH (not `import neural_mesh`) so this lightweight
off-host verifier carries no dependency on the full package's heavy imports;
identity_registry.py is stdlib-only except a lazy eth_account. This execs the
REAL verifier source — it is not a reimplementation.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

_REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "mesh_identity_registry", _REPO / "neural_mesh" / "identity_registry.py")
_ir = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ir)
verify_registry = _ir.verify_registry

_HEX = set("0123456789abcdef")


class PinError(Exception):
    """Raised for an unusable pin; the caller turns it into a fail-closed verdict."""


def _hex64(value, name):
    if not isinstance(value, str) or len(value) != 64 or any(c not in _HEX for c in value):
        raise PinError(f"pin {name} must be 64 lowercase hex characters")
    return value


def load_pin(path) -> dict:
    """Read and validate the independently-held pin. Raises PinError (fail-closed)."""
    try:
        raw = Path(path).read_text(encoding="utf8")
    except OSError as exc:
        raise PinError(f"pin unreadable: {exc}") from exc
    try:
        pin = json.loads(raw)
    except ValueError as exc:
        raise PinError(f"pin malformed JSON: {exc}") from exc
    if not isinstance(pin, dict):
        raise PinError("pin must be a JSON object")
    for key in ("ledger_genesis", "anchored_prefix_head", "anchored_prefix_records"):
        if key not in pin:
            raise PinError(f"pin missing key: {key}")
    _hex64(pin["ledger_genesis"], "ledger_genesis")
    _hex64(pin["anchored_prefix_head"], "anchored_prefix_head")
    rec = pin["anchored_prefix_records"]
    if type(rec) is not int or rec < 1:
        raise PinError("pin anchored_prefix_records must be a positive integer")
    return pin


def _read_lines(path):
    return [ln for ln in Path(path).read_text(encoding="utf8").splitlines() if ln.strip()]


def check_pin_drift(registry_path, pin: dict) -> dict:
    """Return a verdict dict {ok, kind?, reason?, ...}. Pure over the given inputs."""
    genesis = pin["ledger_genesis"]
    prefix_head = pin["anchored_prefix_head"]
    k = pin["anchored_prefix_records"]
    reg = str(registry_path)

    # (1) full registry internally authentic (signatures + chain + genesis).
    full = verify_registry(reg, genesis, expected_head=None)
    if not full["ok"]:
        return dict(ok=False, kind="registry-integrity",
                    reason=full.get("reason", "registry failed internal verification"),
                    entries=full.get("entries", 0))

    lines = _read_lines(reg)
    if len(lines) < k:
        return dict(ok=False, kind="truncation",
                    reason=f"registry has {len(lines)} records, fewer than the "
                           f"{k}-record pinned prefix — pinned bindings were dropped",
                    entries=len(lines))

    # (2) anchored prefix must hash to the independently-held (git) head.
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        pth = Path(td) / "prefix.jsonl"
        pth.write_text("\n".join(lines[:k]) + "\n", encoding="utf8")
        pfx = verify_registry(str(pth), genesis, expected_head=prefix_head)
    if not pfx["ok"]:
        return dict(ok=False, kind="prefix-mismatch",
                    reason=pfx.get("reason") or
                           "anchored prefix head != independently held pin "
                           "(rollback or forged rebind of a pinned label)",
                    entries=full["entries"])

    return dict(ok=True, entries=full["entries"], labels=sorted(full["bindings"]),
                live_head=full["head"], anchored_prefix_head=prefix_head,
                anchored_records=k, growth_beyond_prefix=full["entries"] - k)


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Identity-registry pin-drift check")
    ap.add_argument("--registry", required=True, help="path to the pulled identities.jsonl")
    ap.add_argument("--pin", required=True, help="path to the independently-held pin JSON")
    a = ap.parse_args(argv)
    try:
        pin = load_pin(a.pin)
    except PinError as exc:
        print(json.dumps(dict(ok=False, kind="pin-error", reason=str(exc)), sort_keys=True))
        return 2
    verdict = check_pin_drift(a.registry, pin)
    print(json.dumps(verdict, sort_keys=True))
    return 0 if verdict["ok"] else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
