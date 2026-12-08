import unittest

from research.lab.overlapping_circle_lattice import (
    hex_cluster,
    invariants,
    neighbor_edges,
    squared_distance,
)


class TestOverlappingCircleLattice(unittest.TestCase):
    def test_cluster_counts(self):
        self.assertEqual(len(hex_cluster(0)), 1)
        self.assertEqual(len(hex_cluster(1)), 7)
        self.assertEqual(len(hex_cluster(2)), 19)
        self.assertEqual(len(hex_cluster(3)), 37)

    def test_unit_neighbors_are_exact(self):
        pts = hex_cluster(2)
        for a, b in neighbor_edges(pts):
            self.assertEqual(squared_distance(a, b), 1)

    def test_reference_templates(self):
        r1 = invariants(1)
        r2 = invariants(2)
        self.assertEqual(r1["circle_count"], 7)
        self.assertEqual(r2["circle_count"], 19)
        self.assertEqual(r1["circle_count"], r1["expected_circle_count"])
        self.assertEqual(r2["circle_count"], r2["expected_circle_count"])

    def test_template_has_no_historical_promotion(self):
        inv = invariants(2)
        self.assertEqual(inv["claim_scope"], "exact equal-circle center geometry only")
        self.assertIn("historical transmission", inv["does_not_establish"])
        self.assertIn("ancient use of the name Flower of Life", inv["does_not_establish"])


if __name__ == "__main__":
    unittest.main()
