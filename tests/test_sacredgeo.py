import json
from pathlib import Path
import unittest

from sacredgeo import (
    SiteRecord,
    angular_difference_deg,
    great_circle_km,
    initial_bearing_deg,
)


ROOT = Path(__file__).resolve().parents[1]


class TestSiteRecord(unittest.TestCase):
    def test_valid_record(self):
        SiteRecord(
            site_id="SYNTH-001",
            name="Synthetic control",
            latitude_deg=0.0,
            longitude_deg=0.0,
            coordinate_uncertainty_m=10.0,
            site_type="SYNTHETIC",
            source_uri="urn:synthetic",
        ).validate()

    def test_invalid_latitude_rejected(self):
        record = SiteRecord(
            site_id="BAD",
            name="Bad latitude",
            latitude_deg=90.1,
            longitude_deg=0.0,
            coordinate_uncertainty_m=0.0,
            site_type="SYNTHETIC",
            source_uri="urn:synthetic",
        )
        with self.assertRaises(ValueError):
            record.validate()

    def test_reversed_chronology_rejected(self):
        record = SiteRecord(
            site_id="BAD-DATE",
            name="Bad chronology",
            latitude_deg=0.0,
            longitude_deg=0.0,
            coordinate_uncertainty_m=0.0,
            site_type="SYNTHETIC",
            source_uri="urn:synthetic",
            date_start_year=100,
            date_end_year=-100,
        )
        with self.assertRaises(ValueError):
            record.validate()


class TestGeodesy(unittest.TestCase):
    def test_quarter_circumference(self):
        self.assertAlmostEqual(great_circle_km(0, 0, 0, 90), 10007.557, places=2)

    def test_distance_is_symmetric(self):
        a = great_circle_km(35.0, -80.0, -20.0, 120.0)
        b = great_circle_km(-20.0, 120.0, 35.0, -80.0)
        self.assertAlmostEqual(a, b, places=10)

    def test_due_east_bearing(self):
        self.assertAlmostEqual(initial_bearing_deg(0, 0, 0, 90), 90.0, places=10)

    def test_identical_point_bearing_is_undefined(self):
        with self.assertRaises(ValueError):
            initial_bearing_deg(1, 2, 1, 2)

    def test_angular_difference_wraps(self):
        self.assertAlmostEqual(angular_difference_deg(359.0, 1.0), 2.0)
        self.assertAlmostEqual(angular_difference_deg(10.0, 190.0), 180.0)


class TestResearchContracts(unittest.TestCase):
    def test_schema_requires_provenance_and_uncertainty(self):
        schema = json.loads((ROOT / "data/site_record_schema_v0.1.json").read_text())
        self.assertIn("provenance", schema["required"])
        self.assertIn("coordinates", schema["required"])
        self.assertIn("uncertainty_m", schema["properties"]["coordinates"]["required"])

    def test_preregistration_has_holdout_and_claim_boundary(self):
        prereg = json.loads((ROOT / "data/prereg_sg001_global_baseline.json").read_text())
        self.assertEqual(prereg["status"], "DRAFT_PREREGISTRATION")
        self.assertIn("confirmation_dataset", prereg["dataset_governance"])
        forbidden = " ".join(prereg["claim_boundary"]["cannot_establish"]).lower()
        self.assertIn("divine causation", forbidden)
        self.assertIn("lost advanced technology", forbidden)
        self.assertIn("holm", prereg["multiplicity"]["confirmatory"].lower())


if __name__ == "__main__":
    unittest.main()
