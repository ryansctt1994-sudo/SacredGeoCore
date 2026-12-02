import copy
import unittest

from smc.firewall import Claim, ClaimType as T, Evidence, EvidenceKind as K, audit
from smc.kernel import build_all
from smc.receipts import FloatInEvidence, canonical_bytes, make_receipt, verify_receipt


class TestReceipts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rs = build_all()

    def test_all_pass_and_firewall_accepts(self):
        for r in self.rs:
            self.assertEqual(r["status"], "PASS", r["object_id"])
            self.assertTrue(r["claim"]["firewall"]["accepted"], r["object_id"])
            self.assertEqual(verify_receipt(r), [])

    def test_deterministic(self):
        again = build_all()
        self.assertEqual([canonical_bytes(r) for r in self.rs], [canonical_bytes(r) for r in again])

    def test_tamper_detected(self):
        r = copy.deepcopy(self.rs[0])
        r["invariants"]["diagonal_over_side_squared"]["sqrt5"] = "1/3"
        self.assertIn("invariants_digest mismatch", verify_receipt(r))
        r = copy.deepcopy(self.rs[0])
        r["checks"][0]["passed"] = False
        self.assertTrue(verify_receipt(r))

    def test_float_rejected(self):
        with self.assertRaises(FloatInEvidence):
            make_receipt(object_id="x", domain="x", claim={}, implementation={}, spec={},
                         checks=[{"id": "a", "passed": True}], invariants={"v": 1.618})

    def test_loom_is_never_evidentiary(self):
        for r in self.rs:
            for note in r["loom"]:
                self.assertFalse(note["evidentiary"])


class TestFirewall(unittest.TestCase):
    def test_statistical_needs_all_three(self):
        partial = Claim("s", T.STATISTICAL, "x", (Evidence(K.NULL_MODEL, "-"), Evidence(K.PREREGISTRATION, "-")))
        self.assertFalse(audit(partial).accepted)
        full = Claim("s", T.STATISTICAL, "x", (Evidence(K.NULL_MODEL, "-"), Evidence(K.PREREGISTRATION, "-"),
                                               Evidence(K.MULTIPLE_TESTING_CORRECTION, "-")))
        self.assertTrue(audit(full).accepted)

    def test_sampling_is_not_proof(self):
        c = Claim("m", T.MATH, "x", (Evidence(K.SAMPLED_COMPUTATION, "-"), Evidence(K.RECEIPT, "-")))
        self.assertFalse(audit(c).accepted)

    def test_ai_alone_never_warrants(self):
        c = Claim("m", T.COMPUTATIONAL, "x", (Evidence(K.AI_SUGGESTION, "-"),))
        self.assertFalse(audit(c).accepted)

    def test_rejected_upstream_poisons_downstream(self):
        bad = Claim("b", T.MATH, "unproven", ())
        good_type = Claim("g", T.COMPUTATIONAL, "x", (Evidence(K.RECEIPT, "-"),), (bad,))
        self.assertFalse(audit(good_type).accepted)

    def test_selftest_receipt_covers_every_rule(self):
        from smc.kernel import r_firewall
        fw = r_firewall()
        from smc.firewall import FORBIDDEN_PROMOTIONS
        passed = {c["id"] for c in fw["checks"] if c["passed"]}
        for label, *_ in FORBIDDEN_PROMOTIONS:
            self.assertIn(f"rejects:{label}", passed)
            case = next(c for c in fw["invariants"]["cases"] if c["case"] == label)
            self.assertIn(f"FORBIDDEN:{label}", case["reason_codes"])   # rejected by name, in the invariants
        for extra in ("rejects:upstream_rejection_propagates", "rejects:transitive_poisoning",
                      "accepts:accepted_upstream_does_not_poison"):
            self.assertIn(extra, passed)


if __name__ == "__main__":
    unittest.main()
