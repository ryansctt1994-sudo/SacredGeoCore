import contextlib
import copy
import io
import json
import tempfile
import unittest
from pathlib import Path

from sacredgeo import records as rec


def sample(**top):
    r = {"site_id": "SYNTH-1", "name": "Synthetic control", "site_type": "SYNTHETIC",
         "coordinates": {"latitude_deg": 1.5, "longitude_deg": 2, "uncertainty_m": 10, "datum": "WGS84"},
         "chronology": {"status": "RANGE", "start_year": -300, "end_year": -200},
         "associations": {"sacred": False, "divine_feminine": False, "water": "UNKNOWN",
                          "cave": "NO", "mountain": "NO"},
         "provenance": {"source_uri": "urn:synthetic", "source_type": "OTHER",
                        "accessed_date": "2026-12-26", "coordinate_source": "invented"},
         "evidence_grade": "UNVERIFIED"}
    r.update(top)
    return r


class TestSiteRecords(unittest.TestCase):
    def test_valid_record_converts(self):
        site = rec.to_site_record(sample())
        self.assertEqual((site.latitude_deg, site.date_start_year), (1.5, -300))
        self.assertEqual(rec.record_errors(sample(orientation=None)), [])

    def test_bad_values_rejected(self):
        cases = [("coordinates", "latitude_deg", 91), ("coordinates", "latitude_deg", True),
                 ("coordinates", "uncertainty_m", -1), ("coordinates", "uncertainty_m", float("nan")),
                 ("coordinates", "uncertainty_m", 10 ** 400), ("coordinates", "extra", 1),
                 ("coordinates", "datum", " "), ("chronology", "start_year", 1.5),
                 ("chronology", "start_year", 5), ("chronology", "end_year", None),
                 ("associations", "water", "MAYBE"), ("associations", "sacred", "yes"),
                 ("associations", "mythic_motifs", ["a", "a"]),
                 ("provenance", "accessed_date", "2026-02-30"),
                 ("provenance", "accessed_date", "20261226")]
        for section, key, value in cases:
            with self.subTest(field=f"{section}.{key}", value=str(value)[:20]):
                r = sample()
                r[section][key] = value
                self.assertTrue(rec.record_errors(r))
                with self.assertRaises(ValueError):
                    rec.to_site_record(r)

    def test_every_required_field_is_required(self):
        for key in sample():
            with self.subTest(key=key):
                r = sample()
                del r[key]
                self.assertTrue(rec.record_errors(r))
        for bad in (None, [], "x", 3):
            self.assertTrue(rec.record_errors(bad))

    def test_orientation_bounds(self):
        o = {"azimuth_deg": 359.9, "uncertainty_deg": 1, "reference": "TRUE_NORTH"}
        self.assertEqual(rec.record_errors(sample(orientation=o)), [])
        self.assertTrue(rec.record_errors(sample(orientation={**o, "azimuth_deg": 360})))

    def test_dated_needs_a_year(self):
        self.assertTrue(rec.record_errors(sample(chronology={"status": "DATED"})))
        self.assertEqual(rec.record_errors(sample(chronology={"status": "UNRESOLVED"})), [])

    def test_duplicate_site_id(self):
        self.assertEqual(rec.dataset_errors([sample(), sample(site_id="SYNTH-2")]), [])
        self.assertIn("repeats record 0", rec.dataset_errors([sample(), sample()])[0])
        self.assertTrue(rec.dataset_errors({}))

    def test_unknown_schema_keyword_refused(self):
        schema = copy.deepcopy(rec._schema())
        schema["properties"]["name"]["pattern"] = "x"
        with self.assertRaisesRegex(ValueError, "unsupported schema keywords"):
            rec._check_schema(schema)

    def test_strict_json(self):
        for text in ('{"a":1,"a":2}', '[NaN]', '[Infinity]'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                rec.loads(text)

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(io.StringIO()):
            path = Path(td) / "d.json"
            path.write_text(json.dumps([sample()]), encoding="utf-8")
            self.assertEqual(rec.main([str(path)]), 0)
            path.write_text(json.dumps([sample(), sample()]), encoding="utf-8")
            self.assertEqual(rec.main([str(path)]), 1)
            self.assertEqual(rec.main([str(path) + ".missing"]), 1)
            self.assertEqual(rec.main([]), 2)


if __name__ == "__main__":
    unittest.main()
