import random
import unittest
from fractions import Fraction

from smc.exact import PHI, Q3, Q5, QQ, QuadField, canonical_q_sqrt


class TestExactField(unittest.TestCase):
    def test_phi_identities(self):
        self.assertEqual(PHI * PHI, PHI + 1)
        self.assertEqual(1 / PHI, PHI - 1)
        self.assertEqual(PHI ** 10, 55 * PHI + 34)  # phi^n = F_n phi + F_{n-1}

    def test_sign_agrees_with_real_embedding(self):
        rng = random.Random(7)
        K = QuadField(Q5, Q5(10, 2), "K")
        for _ in range(400):
            a = Q5(Fraction(rng.randint(-50, 50), rng.randint(1, 9)), Fraction(rng.randint(-50, 50), rng.randint(1, 9)))
            b = Q5(Fraction(rng.randint(-50, 50), rng.randint(1, 9)), Fraction(rng.randint(-50, 50), rng.randint(1, 9)))
            x = K(a, b)
            f = x.approx()
            if abs(f) > 1e-9:
                self.assertEqual(x.sign(), 1 if f > 0 else -1)

    def test_tower_lifting_and_inverse(self):
        K = QuadField(Q5, Q5(10, 2), "K")
        s = K.gen
        self.assertEqual(s * s, Q5(10, 2))
        self.assertEqual((Q5.gen + s) * (Q5.gen + s).inverse(), 1)
        self.assertEqual(hash(K.coerce(PHI)), hash(PHI))

    def test_floats_forbidden(self):
        with self.assertRaises(TypeError):
            Q5(0.5)
        with self.assertRaises(ValueError):
            QuadField(QQ, 4, "trivial")

    def test_canonical_form(self):
        self.assertEqual(canonical_q_sqrt(PHI * PHI, 5), {"rational": "3/2", "sqrt5": "1/2"})
        self.assertEqual(canonical_q_sqrt(Q3.gen / 2, 3), {"rational": "0", "sqrt3": "1/2"})


if __name__ == "__main__":
    unittest.main()
