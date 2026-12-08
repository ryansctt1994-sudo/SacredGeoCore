"""Regression fixtures for near-degenerate bearings under measured-site error."""
import unittest

from sacredgeo.site import SiteRecord, initial_bearing_deg
from sacredgeo.stability import assess_site_bearing


def site(name, lat, lon, uncertainty_m):
    return SiteRecord(site_id=name, name=name, latitude_deg=lat,
                      longitude_deg=lon, coordinate_uncertainty_m=uncertainty_m,
                      site_type="SYNTHETIC", source_uri="urn:synthetic")


class TestMeasuredBearingStability(unittest.TestCase):
    def test_near_antipodal_perturbation_not_promoted(self):
        origin = site("o", 0, 0, 0.001)
        east = site("east", 0, 179.999999999, 0.001)
        north = site("north", 0.0000000009, 179.999999999, 0.001)
        south = site("south", -0.0000000009, 179.999999999, 0.001)
        # Nominal mathematical bearings are highly sensitive near antipodes.
        self.assertNotAlmostEqual(initial_bearing_deg(0, 0, *(
            north.latitude_deg, north.longitude_deg)),
            initial_bearing_deg(0, 0, *(
            south.latitude_deg, south.longitude_deg)), places=0)
        for target in (east, north, south):
            with self.subTest(target=target.name):
                assessment = assess_site_bearing(origin, target)
                self.assertEqual(assessment.status, "UNSTABLE")
                self.assertIsNone(assessment.bearing_deg)

    def test_near_coincident_points_guard(self):
        origin = site("o", 0, 0, 0.001)
        near = site("near", 0, 0.000000000001, 0.001)
        report = assess_site_bearing(origin, near)
        self.assertEqual(report.status, "UNSTABLE")
        self.assertIsNone(report.bearing_deg)

    def test_near_polar_origin_guard(self):
        origin = site("o", 89.999999999, 0, 0.001)
        destination = site("d", 10, 60, 0.001)
        self.assertEqual(assess_site_bearing(origin, destination).status, "UNSTABLE")

    def test_exact_undefined_is_preserved(self):
        origin = site("o", 0, 0, 1)
        for dest in (site("same", 0, 0, 1), site("antipode", 0, 180, 1)):
            with self.subTest(dest=dest.name):
                r = assess_site_bearing(origin, dest)
                self.assertEqual(r.status, "UNDEFINED")
                self.assertIsNone(r.bearing_deg)

    def test_distant_points_resolve_under_reported_uncertainty(self):
        a = site("a", 10, 20, 1)
        b = site("b", 20, 40, 1)
        result = assess_site_bearing(a, b)
        self.assertEqual(result.status, "NON_SINGULAR_WITHIN_DECLARED_BOUNDS")
        self.assertGreaterEqual(result.bearing_deg, 0)
        self.assertLess(result.bearing_deg, 360)

    def test_invalid_uncertainty_rejected(self):
        with self.assertRaises(ValueError):
            assess_site_bearing(site("a", 0, 0, float("nan")),
                                site("b", 1, 1, 1))


if __name__ == "__main__":
    unittest.main()
