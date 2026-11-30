import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBJ = ROOT / "research" / "historical" / "overlapping_circles_provenance.json"


class TestOverlappingCircleProvenance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obj = json.loads(OBJ.read_text(encoding="utf-8"))

    def test_sources_are_museum_bound(self):
        self.assertGreaterEqual(len(self.obj["sources"]), 3)
        for src in self.obj["sources"]:
            with self.subTest(source=src["source_id"]):
                self.assertEqual(src["institution"], "The Metropolitan Museum of Art")
                self.assertTrue(src["url"].startswith("https://www.metmuseum.org/"))

    def test_modern_name_is_not_back_projected(self):
        boundary = " ".join(self.obj["does_not_establish"])
        self.assertIn("called the motif 'Flower of Life'", boundary)
        self.assertIn("modern sacred-geometry doctrines", boundary)

    def test_geometry_antiquity_is_narrow_claim(self):
        self.assertIn("antiquity of the geometric motif", self.obj["claim"])
        self.assertIn("not antiquity of the modern name", self.obj["claim"])


if __name__ == "__main__":
    unittest.main()
