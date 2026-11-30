import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "research" / "specs" / "sriyantra_chiodo_minimal.json"


class TestSriYantraChiodoSpec(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = json.loads(SPEC.read_text(encoding="utf-8"))

    def test_triangle_partition(self):
        t = self.spec["triangle_indexing"]
        self.assertEqual(len(t["triangles"]), 9)
        self.assertEqual(set(t["downward"]) | set(t["upward"]), set(t["triangles"]))
        self.assertFalse(set(t["downward"]) & set(t["upward"]))
        self.assertEqual(len(t["downward"]), 5)
        self.assertEqual(len(t["upward"]), 4)

    def test_condition_counts_match_source_spec(self):
        c = self.spec["conditions"]
        self.assertEqual(c["i"]["triangles"], ["t3", "t7"])
        self.assertEqual(len(c["ii"]["ordered_pairs"]), 7)
        self.assertEqual(len(c["iii"]["triples"]), 12)

    def test_condition_iii_orientation_roles(self):
        down = set(self.spec["triangle_indexing"]["downward"])
        up = set(self.spec["triangle_indexing"]["upward"])
        for t_down, _t_base, t_up in self.spec["conditions"]["iii"]["triples"]:
            with self.subTest(triple=(t_down, _t_base, t_up)):
                self.assertIn(t_down, down)
                self.assertIn(t_up, up)

    def test_spec_preserves_evidence_ceiling(self):
        self.assertEqual(self.spec["standing"], "SOURCE_DERIVED_SPECIFICATION")
        self.assertIn("uniqueness of the Śrī Yantra", self.spec["does_not_establish"])
        self.assertIn("theological meaning", self.spec["does_not_establish"])


if __name__ == "__main__":
    unittest.main()
