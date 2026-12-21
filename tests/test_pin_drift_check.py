"""Pin-drift watchdog — RED-first tests (restored v-ops security check).

Fixtures are built with the REAL IdentityRegistry (real EIP-191 signing +
recovery), not hand-rolled JSON, so a passing test proves the actual crypto
path is authentic. The load-bearing case is `test_forged_rebind_caught_by_pin`:
an attacker who can WRITE the registry but not hold a pinned label's private key
can still forge `label -> their own address` with a VALID self-signature —
internal verification passes; only the independently-held (git) prefix pin
catches it. `test_never_pin_the_suspect_own_head` documents the anti-circular
rule (docs/identity-registry.md line 5).
"""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from eth_account import Account
from eth_account.messages import encode_defunct

_ROOT = Path(__file__).resolve().parents[1]


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, _ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pdc = _load("pin_drift_check", "scripts/pin_drift_check.py")
ir_mod = _load("mesh_identity_registry_for_test", "neural_mesh/identity_registry.py")

GEN = "a5edd377c43122894b3dc613f5dc359d56a156baad27262ef01127c752c13452"  # hex64 chain_id
IdentityRegistry = ir_mod.IdentityRegistry


def _sig(key, agent, addr, prev, rev):
    msg = IdentityRegistry.challenge(agent, addr, GEN, prev, rev)
    return "0x" + key.sign_message(encode_defunct(text=msg)).signature.hex()


def _bind(ir, agent, key, prev, rev):
    addr = key.address
    return ir.bind(agent, addr, _sig(key, agent, addr, prev, rev), expected_head=prev)


class PinDriftBase(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.mkdtemp()
        self.path = str(Path(self.td) / "identities.jsonl")
        ir = IdentityRegistry(self.path, GEN)
        self.k_alpha, self.k_beta, self.k_gamma = Account.create(), Account.create(), Account.create()
        r1 = _bind(ir, "alpha", self.k_alpha, "", 1)
        self.h1 = r1["record_hash"]
        r2 = _bind(ir, "beta", self.k_beta, self.h1, 1)
        self.prefix_head = r2["record_hash"]          # head after the 2-record pinned prefix
        _bind(ir, "gamma", self.k_gamma, self.prefix_head, 1)  # authorized growth
        self.pin = {"ledger_genesis": GEN,
                    "anchored_prefix_head": self.prefix_head,
                    "anchored_prefix_records": 2}

    def _pin_file(self, pin=None):
        p = Path(self.td) / "pin.json"
        p.write_text(json.dumps(pin if pin is not None else self.pin), encoding="utf8")
        return str(p)

    def _lines(self, path=None):
        return [l for l in Path(path or self.path).read_text().splitlines() if l.strip()]


class TestAuthentic(PinDriftBase):
    def test_authentic_registry_passes(self):
        v = pdc.check_pin_drift(self.path, self.pin)
        self.assertTrue(v["ok"], v)
        self.assertEqual(v["entries"], 3)
        self.assertEqual(v["anchored_records"], 2)
        self.assertEqual(v["growth_beyond_prefix"], 1)   # gamma is authorized growth
        self.assertEqual(v["labels"], ["alpha", "beta", "gamma"])
        self.assertEqual(v["live_head"], self._lines()[-1] and  # final record_hash
                         json.loads(self._lines()[-1])["record_hash"])


class TestForgedRebind(PinDriftBase):
    def _forged_path(self):
        """Attacker rewrites the pinned prefix: alpha & beta -> attacker address,
        each with a VALID self-signature (attacker controls the new key, not the
        old labels' keys). Internally authentic, but the prefix head changes."""
        bad = Account.create()
        fp = str(Path(self.td) / "forged.jsonl")
        ir2 = IdentityRegistry(fp, GEN)
        b1 = _bind(ir2, "alpha", bad, "", 1)
        _bind(ir2, "beta", bad, b1["record_hash"], 1)
        return fp, b1, ir2

    def test_forged_rebind_caught_by_pin(self):
        fp, _, _ = self._forged_path()
        v = pdc.check_pin_drift(fp, self.pin)
        self.assertFalse(v["ok"])
        self.assertEqual(v["kind"], "prefix-mismatch")   # the git pin is what catches it

    def test_never_pin_the_suspect_own_head(self):
        """Anti-circular (docs line 5): if you take the forged registry's OWN head
        as the pin, it rubber-stamps. This is exactly why the pin must be held
        independently (git), never derived from the registry under test."""
        fp, _, ir2 = self._forged_path()
        forged_head = ir2.resolve("beta", expected_head=None)["record_hash"]
        suspect_pin = {"ledger_genesis": GEN, "anchored_prefix_head": forged_head,
                        "anchored_prefix_records": 2}
        # with the suspect's own head as pin -> passes (proves the pin is load-bearing)
        self.assertTrue(pdc.check_pin_drift(fp, suspect_pin)["ok"])
        # with the independent git pin -> fails
        self.assertFalse(pdc.check_pin_drift(fp, self.pin)["ok"])


class TestIntegrityAndShape(PinDriftBase):
    def test_unsigned_tamper_breaks_internal_authenticity(self):
        # flip an address on a NON-pinned (growth) record without re-signing
        lines = self._lines()
        rec = json.loads(lines[2]); rec["address"] = self.k_alpha.address  # gamma->alpha addr, stale sig
        lines[2] = json.dumps(rec, sort_keys=True, separators=(",", ":"))
        tp = Path(self.td) / "tamper.jsonl"; tp.write_text("\n".join(lines) + "\n")
        v = pdc.check_pin_drift(str(tp), self.pin)
        self.assertFalse(v["ok"]); self.assertEqual(v["kind"], "registry-integrity")

    def test_truncation_dropping_pinned_record_caught(self):
        tp = Path(self.td) / "trunc.jsonl"
        tp.write_text("\n".join(self._lines()[:1]) + "\n")   # only 1 record < pinned 2
        v = pdc.check_pin_drift(str(tp), self.pin)
        self.assertFalse(v["ok"]); self.assertEqual(v["kind"], "truncation")

    def test_genesis_mismatch_caught(self):
        bad_pin = dict(self.pin, ledger_genesis="b" * 64)
        v = pdc.check_pin_drift(self.path, bad_pin)
        self.assertFalse(v["ok"]); self.assertEqual(v["kind"], "registry-integrity")

    def test_extra_authorized_growth_still_passes(self):
        ir = IdentityRegistry(self.path, GEN)
        live_head = json.loads(self._lines()[-1])["record_hash"]
        _bind(ir, "delta", Account.create(), live_head, 1)   # a 4th binding after the pin
        v = pdc.check_pin_drift(self.path, self.pin)
        self.assertTrue(v["ok"], v); self.assertEqual(v["entries"], 4)
        self.assertEqual(v["growth_beyond_prefix"], 2)


class TestPinFailClosed(PinDriftBase):
    def test_missing_pin_raises(self):
        with self.assertRaises(pdc.PinError):
            pdc.load_pin(str(Path(self.td) / "nope.json"))

    def test_malformed_json_raises(self):
        p = Path(self.td) / "bad.json"; p.write_text("{not json")
        with self.assertRaises(pdc.PinError):
            pdc.load_pin(str(p))

    def test_missing_key_raises(self):
        p = Path(self.td) / "missk.json"; p.write_text(json.dumps({"ledger_genesis": GEN}))
        with self.assertRaises(pdc.PinError):
            pdc.load_pin(str(p))

    def test_bad_hex_raises(self):
        bad = dict(self.pin, anchored_prefix_head="zz")
        p = Path(self.td) / "badhex.json"; p.write_text(json.dumps(bad))
        with self.assertRaises(pdc.PinError):
            pdc.load_pin(str(p))

    def test_zero_records_raises(self):
        bad = dict(self.pin, anchored_prefix_records=0)
        p = Path(self.td) / "zero.json"; p.write_text(json.dumps(bad))
        with self.assertRaises(pdc.PinError):
            pdc.load_pin(str(p))


class TestMainExitCodes(PinDriftBase):
    def test_zero_on_authentic(self):
        self.assertEqual(pdc.main(["--registry", self.path, "--pin", self._pin_file()]), 0)

    def test_one_on_drift(self):
        bad = Account.create(); fp = str(Path(self.td) / "f.jsonl")
        ir2 = IdentityRegistry(fp, GEN); b1 = _bind(ir2, "alpha", bad, "", 1)
        _bind(ir2, "beta", bad, b1["record_hash"], 1)
        self.assertEqual(pdc.main(["--registry", fp, "--pin", self._pin_file()]), 1)

    def test_two_on_pin_error(self):
        self.assertEqual(
            pdc.main(["--registry", self.path, "--pin", str(Path(self.td) / "gone.json")]), 2)


if __name__ == "__main__":
    unittest.main()
