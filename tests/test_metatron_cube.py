import json
import unittest
from fractions import Fraction as F
from itertools import combinations_with_replacement, permutations, product

from research.lab import metatron_cube as mc


def rows_orthogonal(columns):
    """Independent of Gauss's criterion: a 2x3 matrix is a scaled orthographic
    projection iff its real rows have equal length and are perpendicular.
    Real coordinates are (2x+y)/2 and y*sqrt(3)/2, so integers suffice."""
    top = [2 * x + y for x, y in columns]
    low = [y for _, y in columns]
    return any(top) and sum(v * v for v in top) == 3 * sum(v * v for v in low) \
        and sum(a * b for a, b in zip(top, low)) == 0


class TestFigures(unittest.TestCase):
    def test_counts(self):
        flower, (cube, _) = mc.flower_facts(), mc.metatron_facts()
        self.assertEqual((flower["circles"], cube["points"], cube["segments"]), (19, 13, 78))
        self.assertEqual(flower["metatron_centres_among_flower_centres"], 13)

    def test_circle_meets_lie_on_both_circles(self):
        for d, count in (((1, 0), 2), ((1, 1), 2), ((2, 0), 1)):
            meets = mc.circle_meets((0, 0), d)
            self.assertEqual(len(meets), count)
            for p in meets:
                self.assertEqual((mc.norm(p), mc.norm(mc.minus(p, d))), (1, 1))

    def test_symmetries_preserve_both_figures(self):
        for f in mc.symmetries():
            for points in (mc.FLOWER, mc.METATRON):
                self.assertEqual(sorted(map(f, points)), points)


class TestSolidsThatFit(unittest.TestCase):
    def test_searches_match_an_independent_criterion(self):
        pts, allowed = mc.METATRON, set(mc.METATRON)
        cubes = set()
        for a, b, c, d in product(pts, repeat=4):
            cols = [mc.minus(p, a) for p in (b, c, d)]
            if rows_orthogonal(cols):
                image = [(a[0] + sum(s * e[0] for s, e in zip(bits, cols)),
                          a[1] + sum(s * e[1] for s, e in zip(bits, cols)))
                         for bits in product((0, 1), repeat=3)]
                if allowed.issuperset(image):
                    cubes.add(tuple(sorted(image)))
        self.assertEqual(cubes, set(mc.cube_views(pts)))
        tetra = {q for q in combinations_with_replacement(pts, 4) if rows_orthogonal(
            [tuple(sum(s * v[i] for s, v in zip(signs, q)) for i in (0, 1))
             for signs in ((1, 1, -1, -1), (1, -1, 1, -1), (1, -1, -1, 1))])}
        self.assertEqual(tetra, {tuple(sorted(v)) for v in mc.tetrahedron_views(pts)})
        self.assertEqual((len(cubes), len(tetra)), (2, 10))

    def test_octahedron_is_the_two_hexagons(self):
        hexagon = tuple(sorted(mc.HEXAGON))
        double = tuple(sorted((2 * x, 2 * y) for x, y in mc.HEXAGON))
        self.assertEqual({tuple(v) for v in mc.octahedron_views(mc.METATRON)}, {hexagon, double})

    def test_search_can_fail(self):
        for name in mc.SEARCHES:
            self.assertEqual(mc.view_summary(name, [(0, 0), (1, 0), (2, 0)])["exact_views"], 0)


class TestGoldenObstruction(unittest.TestCase):
    def test_both_solids_excluded(self):
        for name in ("icosahedron", "dodecahedron"):
            with self.subTest(solid=name):
                result = mc.golden_obstruction(name)
                self.assertEqual(result["regular_pentagons"], 12)
                self.assertTrue(result["excluded_from_every_projection"])

    def test_irrational_for_every_vertex_order(self):
        normal, _, five = mc.pentagons("icosahedron")[0]
        for order in permutations(five):
            self.assertFalse(mc.cross_ratio(normal, order).in_base())

    def test_control_rational_pentagon_has_rational_invariant_ratio(self):
        # A non-regular pentagon with rational vertices, and its image under a
        # rational projective map: same cross-ratio, and rational.
        plane = [(0, 0), (3, 0), (4, 2), (1, 4), (-1, 2)]
        lift = lambda pts: [(F(x), F(y), F(0)) for x, y in pts]
        image = [(F(2 * x + y + 1, x + 2 * y + 5), F(x - y + 3, x + 2 * y + 5)) for x, y in plane]
        n = (F(0), F(0), F(1))
        before, after = (mc.cross_ratio(n, lift(p)) for p in (plane, image))
        self.assertIsInstance(before, F)
        self.assertEqual(before, after)

    def test_icosahedron_hexagons_have_ratio_phi_not_two(self):
        (inner, a), (outer, b) = mc.threefold_radii("icosahedron")
        self.assertEqual((a, b), (6, 6))
        self.assertEqual(outer / inner, mc.PHI * mc.PHI)
        self.assertNotEqual(outer / inner, 4)
        self.assertTrue(mc.icosahedron_hexagons()["inner_times_phi_is_a_60_degree_turn_of_outer"])


class TestSnapshot(unittest.TestCase):
    def test_snapshot_and_renders_regenerate(self):
        doc = mc.run()
        self.assertEqual(doc["status"], "PASS")
        self.assertEqual(mc.RESULT.read_text(encoding="utf-8"), mc.dumps(doc))
        for name, render in mc.SVGS.items():
            self.assertEqual((mc.RENDERS / name).read_text(encoding="utf-8"), render())

    def test_snapshot_is_not_a_receipt(self):
        doc = json.loads(mc.RESULT.read_text(encoding="utf-8"))
        self.assertNotIn("receipt_version", doc)
        self.assertTrue(doc["does_not_establish"])


if __name__ == "__main__":
    unittest.main()
