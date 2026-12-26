"""Committed artifacts that ``smc verify`` does not compare.

``smc verify`` rebuilds the nine object receipts.  These tests tie the manifest,
the SVG renders and the published R2 target digests to them, and reject stray
files that could be mistaken for a receipt.
"""
import json
import re
import unittest
from pathlib import Path

from smc.kernel import manifest
from smc.receipts import canonical_bytes, sha256
from smc.render import RENDERS

REPO = Path(__file__).resolve().parent.parent
RECEIPTS = REPO / "receipts"
REPORTS = {"MANIFEST.json", "REPRODUCTION.json"}


def load(name):
    return json.loads((RECEIPTS / name).read_text(encoding="utf-8"))


class TestCommittedArtifacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = load("MANIFEST.json")
        cls.ids = set(cls.manifest["receipts"])

    def test_receipt_directory_holds_exactly_the_manifest_objects(self):
        self.assertEqual(len(self.ids), 9)
        self.assertEqual({p.name for p in RECEIPTS.iterdir()},
                         {f"{oid}.json" for oid in self.ids} | REPORTS)

    def test_manifest_regenerates_from_committed_receipts(self):
        rebuilt = manifest([load(f"{oid}.json") for oid in self.ids])
        self.assertEqual(canonical_bytes(rebuilt), canonical_bytes(self.manifest))

    def test_reproduction_report_matches_manifest(self):
        report = load("REPRODUCTION.json")
        digest = report.pop("report_digest")
        self.assertEqual(digest, sha256(report))
        self.assertEqual({r["object_id"]: r["primary_invariants_digest"] for r in report["objects"]},
                         {k: v["invariants_digest"] for k, v in self.manifest["receipts"].items()})

    def test_renders_regenerate_identically(self):
        self.assertEqual({p.name for p in (REPO / "renders").iterdir()}, set(RENDERS))
        for name, render in RENDERS.items():
            with self.subTest(render=name):
                self.assertEqual((REPO / "renders" / name).read_text(encoding="utf-8"), render())

    def test_published_r2_targets_match_manifest(self):
        text = (REPO / "docs/R2_REPRODUCTION_PROTOCOL.md").read_text(encoding="utf-8")
        published = dict(re.findall(r"^\| `([A-Z._]+)` \| `([0-9a-f]{64})` \|$", text, re.M))
        self.assertEqual(published, {k: v["invariants_digest"] for k, v in self.manifest["receipts"].items()})


if __name__ == "__main__":
    unittest.main()
