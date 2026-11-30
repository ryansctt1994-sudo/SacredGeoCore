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

    def test_no_sorry(self):
        for p in (LEAN / "SMCProofs").glob("*.lean"):
            self.assertIsNone(re.search(r"\bsorry\b", p.read_text(encoding="utf-8")), p.name)

    def test_receipts_untouched_by_formal_channel(self):
        for p in (REPO / "receipts").glob("*.json"):
            self.assertNotIn("formal_proof", p.read_text(encoding="utf-8"), p.name)


if __name__ == "__main__":
    unittest.main()
