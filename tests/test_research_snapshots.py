import json
import unittest
from pathlib import Path

from research.lab.mythic_compression_demo import run as run_mythic
from research.lab.numeric_symbolism_demo import run as run_numeric

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "research" / "results"


class TestResearchSnapshots(unittest.TestCase):
    def test_numeric_snapshot_regenerates_exactly(self):
        committed = json.loads((RESULTS / "numeric_symbolism_demo_v0.1.json").read_text(encoding="utf-8"))
        self.assertEqual(run_numeric(), committed)

    def test_mythic_snapshot_regenerates_exactly(self):
        committed = json.loads((RESULTS / "mythic_compression_v0.1.json").read_text(encoding="utf-8"))
        self.assertEqual(run_mythic(), committed)

    def test_snapshots_are_not_forge_receipts(self):
        for name in ("numeric_symbolism_demo_v0.1.json", "mythic_compression_v0.1.json"):
            doc = json.loads((RESULTS / name).read_text(encoding="utf-8"))
            self.assertNotIn("receipt_version", doc)
            self.assertNotIn("authority", doc)
            self.assertTrue(doc["does_not_establish"])


if __name__ == "__main__":
    unittest.main()
