import json
import random
import unittest
from fractions import Fraction as F
from unittest import mock

from research.lab import sriyantra as sy
from research.lab import sriyantra_unique as un


def fraction(rng, top=1):
    return top * F(rng.randint(1, 60), 61)


class TestReduction(unittest.TestCase):
    """The two equations against the geometry, exactly, at random rational points."""

    def test_diagram_against_the_formulas(self):
        rng, done = random.Random(7), 0
        while done < 60:
            r, m, t = fraction(rng), fraction(rng), fraction(rng, 4)
            A, s = r * r, t * fraction(rng)
            V, J = 1 + (1 - m) * t, 1 + (1 - m) ** 2 * t
            w = (m * t - s * J) / V
            try:
                tri = sy.build(A, m, t, s, 1 / r)
            except ZeroDivisionError:
                continue
            if w in (0, 1) or not (A - m) or not (A * w + t * w + m * t):
                continue
            q, mu, b = A / t, m / A, w / A ** 2
            depth = lambda X: X / (A + X)
            gap = lambda i: tri[i][2] ** 2 - tri[i][1] * (1 - tri[i][1])
            in_circle = lambda X, Y2: (Y2 - X) / A / (1 + X / A) ** 2
            # (a): the choice rho^2 = 1/A makes triangles 3 and 7 congruent
            self.assertEqual((tri[3][1], tri[3][2]), (1 - tri[7][1], tri[7][2]))
            # (c): triangle 9 against the side condition with q = 0
            X9 = A * (1 - A * m) / (A - m)
            self.assertEqual(tri[9][1], depth(X9))
            self.assertEqual(gap(9), in_circle(X9, X9 + A ** 2 * un.side_condition(A, 0, mu) / (A - m) ** 2))
            # (b): triangle 1 against the side condition
            T = (A * A - w) / (1 - w)
            self.assertEqual(tri[1][1], depth(T))
            self.assertEqual(gap(1), in_circle(T, T + A * A * un.side_condition(A, q, b) / (1 - w) ** 2))
            # rule (1,4,6): closing is the equation of sriyantra.py times known factors
            k = 1 - A * mu
            self.assertEqual(sy.equation(A, m, t, s) * (q + A * k * k),
                             V * t * t * A * A * un.closing(A, q, mu, b))
            # (d): both distances from the centre
            up, down = mu - b + q * b, mu + b + q * b
            self.assertEqual(F(1, 2) - tri[5][1], (1 - A) * up / (2 * (1 + A) * down))
            slope = tri[1][2] / (tri[1][0] - tri[1][1])
            spread = (1 - A) ** 2 + A ** 5 * b * b * (1 + q) ** 2
            self.assertEqual((slope * (tri[1][0] - F(1, 2))) ** 2 / (1 + slope ** 2),
                             A ** 5 * (b * (1 - q) * (1 - A)) ** 2 / (4 * (1 + A) ** 2 * spread))
            done += 1

    def test_polynomials_against_the_equations(self):
        rng = random.Random(8)
        e1, e2 = un.cleared_pair()
        at = lambda e, *v: sum(c * v[0] ** i * v[1] ** j * v[2] ** k for (i, j, k), c in e.items())
        for _ in range(20):
            A, y, z = fraction(rng), 1 + fraction(rng, 3), 1 + fraction(rng, 3)
            U, V, Z = y * y - 1, y * y - A * A, z * z - A * A
            b, mu = U / V, (z * z - 1) / Z
            q = (y * (1 - A * A) / (A * A * U) - 1) / (A * b)
            self.assertEqual(un.side_condition(A, q, b), 0)
            self.assertEqual(at(e1, y, z, A), un.closing(A, q, mu, b) * A ** 9 * U ** 4 * V * Z ** 3)
            squared = ((mu - b + q * b) ** 2 * ((1 - A) ** 2 + A ** 5 * b * b * (1 + q) ** 2)
                       - A ** 5 * b * b * (1 - q) ** 2 * (mu + b + q * b) ** 2)
            self.assertEqual(at(e2, y, z, A), squared * A ** 7 * U ** 4 * V ** 4 * Z ** 2)

    def test_cancelling_is_exact(self):
        x, y = un.variables(2)
        core = x * y + 3
        self.assertEqual(un._divide_out(core * (x * x - y) * (x * x - y), 0, 2, {(0, 1): 1}), core)


class TestArithmetic(unittest.TestCase):
    def test_intervals_contain_the_exact_answer(self):
        rng = random.Random(9)
        inside = lambda iv, x: F(iv.lo, un.UNIT) <= x <= F(iv.hi, un.UNIT)
        for _ in range(300):
            a, b = (F(rng.randint(-99, 99), rng.randint(1, 97)) for _ in range(2))
            ia, ib = (un.Interval.of(v - fraction(rng), v + fraction(rng)) for v in (a, b))
            for op in (lambda u, v: u + v, lambda u, v: u - v, lambda u, v: u * v):
                self.assertTrue(inside(op(ia, ib), op(a, b)))
            if not ib.has_zero():
                self.assertTrue(inside(ia / ib, a / b))
            root = un.Interval.of(a * a, a * a + fraction(rng)).sqrt()
            self.assertTrue(inside(root, abs(a)))

    def test_slopes_against_differences(self):
        h = F(1, 10 ** 20)
        for A, q in ((F(1, 3), F(1, 4)), (F(9, 16), F(1, 2)), (F(7, 8), F(2, 3))):
            J = un.jacobian((A, A), (q, q), 200)
            for col, (da, dq) in enumerate(((h, 0), (0, h))):
                up, low = (un.values((A + k * da,) * 2, (q + k * dq,) * 2, 200) for k in (1, -1))
                for row in range(2):
                    slope = (un.middle(up[row]) - un.middle(low[row])) / (2 * h)
                    self.assertLess(abs(slope - un.middle(J[row][col])), F(1, 10 ** 15))

    def test_irreducibility_test_on_known_cases(self):
        self.assertTrue(un.irreducible_mod([1, 0, 1], 3))
        self.assertFalse(un.irreducible_mod([1, 0, 1], 5))
        self.assertTrue(un.irreducible_mod([1, 1, 1, 1, 1], 2))
        for p in (3, 5, 7, 11, 13):
            self.assertFalse(un.irreducible_mod([1, 0, 0, 0, 1], p))
        self.assertFalse(un.irreducible_mod(un.polynomial(), 421))


class TestProofCanFail(unittest.TestCase):
    def test_cover_cannot_finish_if_the_solution_is_left_out(self):
        elsewhere = ((F(1, 4), F(5, 16)), (F(1, 4), F(5, 16)))
        with mock.patch.object(un, "BOX", elsewhere), self.assertRaises(RuntimeError):
            un.exclude_everything_else(limit=1500)

    def test_no_certificate_away_from_the_solution(self):
        box = ((F(600, 1024), F(605, 1024)), (F(476, 1024), F(481, 1024)))
        image = un.newton(box, 60)
        self.assertFalse(all(b[0] < i[0] and i[1] < b[1] for b, i in zip(box, image)))

    def test_wrong_polynomial_rejected(self):
        poly = un.polynomial()
        poly[87] += 1
        self.assertFalse(un.degree_identity(poly))


class TestSnapshot(unittest.TestCase):
    def test_snapshot_and_render_regenerate(self):
        doc = un.run()
        self.assertEqual(doc["status"], "PASS")
        self.assertEqual(doc["degree"], 174)
        self.assertEqual(un.RESULT.read_text(encoding="utf-8"), sy.dumps(doc))
        self.assertEqual(un.RENDER.read_text(encoding="utf-8"), un.svg())

    def test_snapshot_is_not_a_receipt(self):
        doc = json.loads(un.RESULT.read_text(encoding="utf-8"))
        self.assertNotIn("receipt_version", doc)
        self.assertTrue(doc["does_not_establish"])


if __name__ == "__main__":
    unittest.main()
