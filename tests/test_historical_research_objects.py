import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBJ = ROOT / "research" / "historical" / "metatron_shaddai_314.json"


class TestHistoricalResearchObjects(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obj = json.loads(OBJ.read_text(encoding="utf-8"))

    def test_source_bearing_candidate_has_explicit_scope(self):
        self.assertEqual(cls := self.obj["claim_type"], "HISTORICAL")
        self.assertEqual(self.obj["standing"], "SOURCE_BEARING_CANDIDATE")
        self.assertTrue(self.obj["source_claims"])
        self.assertTrue(self.obj["evidence_scope"])
        self.assertTrue(self.obj["does_not_establish"])

    def test_sources_are_locator_bound(self):
        for src in self.obj["source_claims"]:
            with self.subTest(source=src["source_id"]):
                self.assertTrue(src["locator"])
                self.assertTrue(src["url"].startswith("https://"))
                self.assertTrue(src["supports"])

    def test_historical_object_does_not_claim_theological_or_physical_proof(self):
        forbidden = {
            "ontological identity between Metatron and God",
            "divine intent inferred from arithmetic alone",
            "a physical mechanism",
        }
        self.assertTrue(forbidden <= set(self.obj["does_not_establish"]))


if __name__ == "__main__":
    unittest.main()
