import json
import random
import unittest
from fractions import Fraction as F

from research.lab import sriyantra as sy

# Rejected on purpose: obeys all 21 rules, but four of its small regions are not triangles.
LOOKALIKE = (F(4, 9), F(43, 118), F(118, 117), F(118, 1485), F(3, 2))


def line(p, q):
    """Homogeneous line through two integer points."""
    return (p[1] - q[1], q[0] - p[0], p[0] * q[1] - q[0] * p[1])


def det(a, b, c):
    return (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0]))


class TestExamples(unittest.TestCase):
    def test_rules_recomputed_on_whole_numbers(self):
        # Separate method: integer line equations and 3x3 determinants, from the snapshot.
        doc = json.loads(sy.RESULT.read_text(encoding="utf-8"))
        self.assertEqual(len(doc["examples"]), 3)
        for name, example in doc["examples"].items():
            with self.subTest(name=name):
                d = int(example["circle_diameter"])
                t = {int(i): tuple(map(int, v)) for i, v in example["triangles_apex_base_halfwidth"].items()}
                legs = {i: line((a, 0), (b, h)) for i, (a, b, h) in t.items()}
                bases = {i: line((b, 0), (b, h)) for i, (a, b, h) in t.items()}
                for i in (3, 7):
                    for x, y in ((t[i][0], 0), (t[i][1], t[i][2])):
                        self.assertEqual((2 * x - d) ** 2 + (2 * y) ** 2, d * d)
                for i, j in ((8, 1), (6, 2), (9, 3), (1, 6), (5, 7), (4, 8), (2, 9)):
                    self.assertEqual(t[i][0], t[j][1])
                for i, j, k in ((1, 2, 7), (2, 3, 7), (1, 3, 8), (1, 4, 6), (1, 5, 9), (4, 6, 9),
                                (2, 7, 9), (3, 7, 8), (3, 8, 9), (4, 4, 8), (5, 5, 6), (2, 6, 6)):
                    self.assertEqual(det(legs[i], bases[j], legs[k]), 0)

    def test_every_example_has_43_triangles(self):
        for name, values in sy.EXAMPLES.items():
            with self.subTest(name=name):
                tri = sy.build(*values)
                self.assertTrue(sy.well_formed(tri))
                self.assertEqual(sy.small_regions(tri)[0], {3: 43})

    def test_rules_alone_do_not_guarantee_43_triangles(self):
        tri = sy.build(*LOOKALIKE)
        self.assertEqual(sy.broken_rules(tri), [])
        self.assertEqual(sy.small_regions(tri)[0], {3: 41, 4: 4})

    def test_moving_any_number_breaks_a_rule(self):
        tri = sy.build(*sy.EXAMPLES["small_numbers"])
        for i in tri:
            for k in range(3):
                moved = dict(tri)
                values = list(tri[i])
                values[k] += F(1, 10 ** 12)
                moved[i] = tuple(values)
                with self.subTest(triangle=i, coordinate=k):
                    self.assertTrue(sy.broken_rules(moved))


class TestEquation(unittest.TestCase):
    def test_equation_is_exactly_the_last_rule(self):
        # In coordinates where the circle is Y^2 = X, the error in rule (1,4,6) is
        # -A E / (t (A^2+t) (1+s) (1+(1-m)t)); checked at random points off the solutions.
        rng, tested = random.Random(5), 0
        while tested < 150:
            A, m, u = (F(rng.randint(1, 40), 41) for _ in range(3))
            t = F(rng.randint(1, 60), rng.randint(1, 30))
            s = u * t
            try:
                tri = sy.build(A, m, t, s, F(1))
            except ZeroDivisionError:
                continue
            x = tri[4][1]
            error = (sy.leg(tri[1], x) - sy.leg(tri[6], x)) / (1 - x)
            value = sy.equation(A, m, t, s)
            self.assertEqual(error, -A * value / (t * (A * A + t) * (1 + s) * (1 + (1 - m) * t)))
            self.assertEqual(sy.broken_rules(tri), [("concurrent", 1, 4, 6)] if value else [])
            tested += 1

    def test_closing_values_recover_the_examples(self):
        for A, m, t, s, _ in sy.EXAMPLES.values():
            self.assertIn(s, sy.closing_values(A, m, t))
        self.assertEqual(sy.closing_values(F(1, 2), F(1, 2), F(1)), [])

    def test_perspective_matches_change_of_rho(self):
        A, m, t, s, rho = sy.EXAMPLES["small_numbers"]
        self.assertEqual(sy.perspective(sy.build(A, m, t, s, rho), F(7, 5)), sy.build(A, m, t, s, rho * F(7, 5)))

    def test_every_shape_has_a_view_with_congruent_large_triangles(self):
        # rho^2 = 1/A, so work with the squares of the half widths and the depths.
        for A, *_ in sy.EXAMPLES.values():
            p, r = (1 / A) * A * A / (1 + A), (1 / A) / (1 + 1 / A)
            self.assertEqual(p, 1 - r)

    def test_published_starting_values(self):
        # Huet's base depths for triangles 3, 6, 7, 9 as quoted by Chiodo; floats.
        p, q, r, e = 0.332, 0.537, 0.602, 0.835
        X = [v / (1 - v) / (r / (1 - r)) for v in (p, q, e)]
        A = X[0] ** 0.5
        m = A * (X[2] - 1) / (X[2] - X[0])
        t = (X[1] - X[0]) / (1 - X[1])
        f0, f1, f2 = (sy.equation(A, m, t, v) for v in (0, 1, -1))
        a, b = (f1 + f2) / 2 - f0, (f1 - f2) / 2
        s = min(((-b + k * (b * b - 4 * a * f0) ** 0.5) / (2 * a) for k in (1, -1)), key=abs)
        tri = sy.build(A, m, t, s, (r / (1 - r)) ** 0.5)
        for i, depth in ((3, p), (6, q), (7, r), (9, e)):
            self.assertAlmostEqual(tri[i][1], depth, places=12)
        for i, j, k in sy.CONCURRENT:
            self.assertAlmostEqual(sy.leg(tri[i], tri[j][1]), sy.leg(tri[k], tri[j][1]), places=12)


class TestSnapshot(unittest.TestCase):
    def test_snapshot_and_render_regenerate(self):
        doc = sy.run()
        self.assertEqual(doc["status"], "PASS")
        self.assertEqual(sy.RESULT.read_text(encoding="utf-8"), sy.dumps(doc))
        self.assertEqual(sy.RENDER.read_text(encoding="utf-8"), sy.svg())

    def test_snapshot_is_not_a_receipt(self):
        doc = json.loads(sy.RESULT.read_text(encoding="utf-8"))
        self.assertNotIn("receipt_version", doc)
        self.assertTrue(doc["does_not_establish"])


if __name__ == "__main__":
    unittest.main()
