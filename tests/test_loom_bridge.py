import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLAIMS = ROOT / "research" / "bridge" / "claims.json"
REPRO = ROOT / "receipts" / "REPRODUCTION.json"

INTERPRETIVE_TYPES = {"SYMBOLIC", "PHILOSOPHICAL", "THEOLOGICAL", "SPECULATIVE"}
PROHIBITED_FIELDS = {
    "proof",
    "formal_proof",
    "empirical_result",
    "physical_truth",
    "authorization_grant",
    "execution_authority",
}


class TestLoomBridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(CLAIMS.read_text(encoding="utf-8"))
        cls.repro = json.loads(REPRO.read_text(encoding="utf-8"))
        cls.forge_ids = {row["object_id"] for row in cls.repro["objects"]}

    def test_register_is_explicitly_non_evidentiary(self):
        self.assertEqual(self.doc["schema_version"], "LOOM-BRIDGE/0.1")
        self.assertFalse(self.doc["evidentiary"])
        self.assertEqual(self.doc["authority"], "O0")

    def test_every_claim_is_interpretive_and_non_evidentiary(self):
        for claim in self.doc["claims"]:
            with self.subTest(claim=claim["id"]):
                self.assertIn(claim["claim_type"], INTERPRETIVE_TYPES)
                self.assertIs(claim["evidentiary"], False)
                self.assertTrue(claim["does_not_establish"])
                self.assertTrue(claim["depends_on"])

    def test_dependencies_are_known_forge_objects(self):
        for claim in self.doc["claims"]:
            with self.subTest(claim=claim["id"]):
                self.assertTrue(set(claim["depends_on"]) <= self.forge_ids)

    def test_no_prohibited_promotion_fields(self):
        for claim in self.doc["claims"]:
            with self.subTest(claim=claim["id"]):
                self.assertFalse(PROHIBITED_FIELDS & set(claim))

    def test_claim_ids_are_unique(self):
        ids = [claim["id"] for claim in self.doc["claims"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_forge_does_not_import_loom_or_bridge(self):
        forbidden = ("import research.bridge", "from research.bridge", "docs.loom")
        for path in (ROOT / "smc").rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                for marker in forbidden:
                    self.assertNotIn(marker, text)


if __name__ == "__main__":
    unittest.main()
