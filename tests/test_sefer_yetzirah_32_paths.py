import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBJ = ROOT / "research" / "historical" / "sefer_yetzirah_32_paths.json"


class TestSeferYetzirah32Paths(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obj = json.loads(OBJ.read_text(encoding="utf-8"))

    def test_arithmetic_structure(self):
        a = self.obj["arithmetic_structure"]
        self.assertEqual(a["paths"], 32)
        self.assertEqual(a["sefirot"] + a["foundational_letters"], a["paths"])

    def test_later_tree_is_not_back_projected(self):
        boundary = " ".join(self.obj["does_not_establish"])
        self.assertIn("later Tree-of-Life diagram", boundary)
        self.assertIn("modern cross-system correspondences", boundary)

    def test_sources_are_exact_sections(self):
        locators = {src["locator"] for src in self.obj["sources"]}
        self.assertEqual(locators, {"Sefer Yetzirah 1:1", "Sefer Yetzirah 1:2"})


if __name__ == "__main__":
    unittest.main()
