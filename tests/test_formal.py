import json
import re
import unittest

from smc.formal import LEAN, REPO, THEOREMS, manifest


class TestFormalChannel(unittest.TestCase):
    def test_manifest_is_current(self):
        stored = json.loads((REPO / "formal" / "MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(stored, json.loads(json.dumps(manifest())),
                         "Lean sources changed: run `python -m smc formal`")

    def test_every_indexed_theorem_exists_and_is_audited(self):
        src = "\n".join(p.read_text(encoding="utf-8") for p in (LEAN / "SMCProofs").glob("*.lean"))
        audit = (LEAN / "Audit.lean").read_text(encoding="utf-8")
        for t in THEOREMS:
            short = t["theorem"].split(".")[-1]
            self.assertRegex(src, rf"\btheorem {re.escape(short)}\b", t["theorem"])
            self.assertIn(f"#print axioms {t['theorem']}", audit)

    def test_audit_parser_detects_drift(self):
        from smc.formal import check_audit
        ok = "\n".join(f"'{t['theorem']}' " + (f"depends on axioms: [{', '.join(t['axioms'])}]" if t["axioms"]
                        else "does not depend on any axioms") for t in THEOREMS)
        self.assertEqual(check_audit(ok), [])
        drifted = ok.replace("'SMC.ZPhi.phi_sq' does not depend on any axioms",
                             "'SMC.ZPhi.phi_sq' depends on axioms: [Classical.choice]")
        self.assertEqual(len(check_audit(drifted)), 1)
        self.assertTrue(check_audit(ok + "\n'SMC.ZPhi.phi_unit' depends on axioms: [sorryAx]"))

    def test_no_sorry(self):
        for p in (LEAN / "SMCProofs").glob("*.lean"):
            self.assertIsNone(re.search(r"\bsorry\b", p.read_text(encoding="utf-8")), p.name)

    def test_receipts_untouched_by_formal_channel(self):
        for p in (REPO / "receipts").glob("*.json"):
            self.assertNotIn("formal_proof", p.read_text(encoding="utf-8"), p.name)


if __name__ == "__main__":
    unittest.main()
