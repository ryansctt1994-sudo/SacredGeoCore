import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBJ = ROOT / "research" / "historical" / "sriyantra_concurrency_correction.json"


class TestSriYantraConcurrencyCorrection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obj = json.loads(OBJ.read_text(encoding="utf-8"))

    def test_broad_impossibility_is_explicitly_corrected(self):
        self.assertEqual(self.obj["standing"], "SOURCE_BEARING_CORRECTION")
        self.assertIn("planar concurrent Śrī Yantras form a constructible family", self.obj["corrected_claim"])

    def test_source_is_doi_bound(self):
        src = self.obj["sources"][0]
        self.assertEqual(src["doi"], "10.5802/crmath.163")
        self.assertEqual(src["year"], 2021)
        self.assertTrue(src["supports"])

    def test_stronger_questions_remain_open(self):
        text = " ".join(self.obj["does_not_establish"])
        self.assertIn("unique canonical Śrī Yantra", text)
        self.assertIn("theological or physical claims", text)


if __name__ == "__main__":
    unittest.main()
