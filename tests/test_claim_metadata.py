"""Regression controls for candidate research metadata, not evidence ratification."""
import copy
import unittest

from research.validate_claim_metadata import RESEARCH, inventory, load, validate


class TestResearchClaimMetadata(unittest.TestCase):
    def setUp(self):
        self.expected = inventory()
        self.doc = load(RESEARCH / "claim_metadata.json")

    def test_every_record_has_metadata(self):
        self.assertEqual(validate(self.doc, self.expected), [])
        self.assertGreaterEqual(len(self.expected), 11)

    def test_missing_record_fails(self):
        self.doc["records"].pop(next(iter(self.expected)))
        self.assertTrue(any("missing metadata" in e for e in validate(self.doc, self.expected)))

    def test_each_required_field_fails_when_missing(self):
        id_ = next(iter(self.expected))
        for field in ("assumptions", "method", "negative_controls", "uncertainty",
                      "evidence_ceiling", "reproduction_status"):
            with self.subTest(field=field):
                doc = copy.deepcopy(self.doc)
                del doc["records"][id_][field]
                self.assertTrue(validate(doc, self.expected))

    def test_empty_assumptions_or_method_fail(self):
        id_ = next(iter(self.expected))
        for field, value in (("assumptions", []), ("method", " "),
                             ("negative_controls", None), ("uncertainty", "")):
            with self.subTest(field=field):
                doc = copy.deepcopy(self.doc)
                doc["records"][id_][field] = value
                self.assertTrue(validate(doc, self.expected))

    def test_reject_unwarranted_promotion(self):
        id_ = next(iter(self.expected))
        for field, value in (("evidence_ceiling", "PROOF"),
                             ("reproduction_status", "R2_AGREE"),
                             ("source", "receipts/MANIFEST.json"),
                             ("kind", "MATH")):
            with self.subTest(field=field):
                doc = copy.deepcopy(self.doc)
                doc["records"][id_][field] = value
                self.assertTrue(validate(doc, self.expected))
        self.doc["authority"] = "O1"
        self.assertTrue(validate(self.doc, self.expected))

    def test_orphan_metadata_fails(self):
        self.doc["records"]["UNKNOWN"] = {}
        self.assertTrue(any("unrecognized metadata" in e for e in validate(self.doc, self.expected)))


if __name__ == "__main__":
    unittest.main()
