"""GROK-RAVEN adversarial tests, sweep 2026-11-30, for sacred-geo-baseline-v0.1 @ 98e2c86.

Regression coverage for degenerate geodesy inputs.  Each
case is a geometrically undefined or physically invalid input that the current
primitives silently accept and turn into a definite-looking number.  For an
orientation study (SG-001 H3) a fabricated bearing is evidence contamination.
"""
import math
import unittest

from sacredgeo.site import EARTH_MEAN_RADIUS_KM, SiteRecord, angular_difference_deg, great_circle_km, initial_bearing_deg


class TestDegenerateBearings(unittest.TestCase):
    def test_negative_control_identical_tuple_is_rejected(self):
        with self.assertRaises(ValueError):
            initial_bearing_deg(10.0, 20.0, 10.0, 20.0)

    def test_antimeridian_alias_of_same_point_is_rejected(self):
        # (0, 180) and (0, -180) are the same point: distance ~1.6e-12 km
        self.assertLess(great_circle_km(0, 180, 0, -180), 1e-9)
        with self.assertRaises(ValueError): 
            initial_bearing_deg(0, 180, 0, -180)

    def test_pole_with_different_longitudes_is_rejected(self):
        # (90, 0) and (90, 50) are both the North Pole
        self.assertLess(great_circle_km(90, 0, 90, 50), 1e-9)
        with self.assertRaises(ValueError): 
            initial_bearing_deg(90, 0, 90, 50)

    def test_antipodal_bearing_is_rejected(self):
        # every direction is a great circle to the antipode; bearing is undefined
        with self.assertRaises(ValueError): 
            initial_bearing_deg(0, 0, 0, 180)


    def test_distance_near_the_antipode_keeps_small_gaps(self):
        # asin(sqrt(a)) rounded gaps of up to about 13 cm to nothing
        half_turn = math.pi * EARTH_MEAN_RADIUS_KM
        self.assertAlmostEqual(great_circle_km(0, 0, 0, 180), half_turn, delta=1e-11)
        for e in (1e-7, 1.2e-6, 1e-5, 1e-3, 0.5):
            for lat1, lon1, lat2, lon2, gap in (
                    (0, 0, 0, 180 - e, 180 - (180 - e)), (0, 0, e, 180, e),
                    (30, 20, -30 + e, -160, (-30 + e) + 30), (90, 0, -90 + e, 7, (-90 + e) + 90)):
                expected = math.radians(gap) * EARTH_MEAN_RADIUS_KM
                self.assertAlmostEqual(half_turn - great_circle_km(lat1, lon1, lat2, lon2), expected, delta=1e-10)


    def test_polar_origin_and_destination(self):
        with self.assertRaises(ValueError):
            initial_bearing_deg(90, 0, 30, 20)
        self.assertEqual(initial_bearing_deg(30, 45, 90, 170), 0)
        self.assertEqual(initial_bearing_deg(30, 45, -90, 170), 180)

    def test_nonfinite_and_boolean_primitive_inputs(self):
        for v in (math.nan, math.inf, -math.inf, True, False):
            with self.subTest(value=v):
                with self.assertRaises(ValueError):
                    great_circle_km(v, 0, 0, 0)
                with self.assertRaises(ValueError):
                    initial_bearing_deg(0, v, 0, 1)
                with self.assertRaises(ValueError):
                    great_circle_km(0, 0, 0, 1, radius_km=v)

    def test_nearby_points_not_collapsed(self):
        self.assertAlmostEqual(initial_bearing_deg(0, 0, 0, 1e-10), 90)
        self.assertGreater(great_circle_km(0, 0, 0, 1e-10), 0)


class TestSiteRecordValidation(unittest.TestCase):
    def _rec(self, **kw):
        base = dict(site_id="s", name="n", latitude_deg=0.0, longitude_deg=0.0,
                    coordinate_uncertainty_m=10.0, site_type="t", source_uri="u")
        base.update(kw)
        return SiteRecord(**base)

    def test_negative_control_negative_uncertainty_rejected(self):
        with self.assertRaises(ValueError):
            self._rec(coordinate_uncertainty_m=-1.0).validate()

    def test_nan_uncertainty_rejected(self):
        with self.assertRaises(ValueError): 
            self._rec(coordinate_uncertainty_m=math.nan).validate()

    def test_boolean_coordinates_rejected(self):
        with self.assertRaises((TypeError, ValueError)): 
            self._rec(latitude_deg=True, longitude_deg=False).validate()

    def test_malformed_fields_raise_value_error(self):
        # Includes a NaN year, which used to slip past the start <= end check.
        cases = [{"site_id": None}, {"name": 7}, {"site_type": None}, {"source_uri": " "},
                 {"evidence_grade": ["A"]}, {"coordinate_uncertainty_m": 10 ** 400},
                 {"date_start_year": math.nan, "date_end_year": 3},
                 {"date_start_year": True}, {"date_end_year": 2.5}]
        for kw in cases:
            with self.subTest(**kw), self.assertRaises(ValueError):
                self._rec(**kw).validate()

    def test_valid_chronology_still_accepted(self):
        self._rec(date_start_year=-3000, date_end_year=-2500).validate()
        self._rec(date_start_year=-3000).validate()


class TestAngularDifference(unittest.TestCase):
    def test_overflowing_difference_is_rejected_not_nan(self):
        with self.assertRaises(ValueError):
            angular_difference_deg(1e308, -1e308)


if __name__ == "__main__":
    unittest.main()
