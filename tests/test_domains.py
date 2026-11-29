import unittest

from smc.exact import Q5
from smc.exceptional import cayley_dickson as cd, derivations as dv
from smc.gematria import corpus, hebrew, stats
from smc.geometry import polyhedra


class TestGeometryNegativeControls(unittest.TestCase):
    def test_triangular_prism_is_not_regular(self):
        V = polyhedra.V
        prism = [V(1, 0, 0), V(0, 1, 0), V(-1, -1, 0), V(1, 0, 2), V(0, 1, 2), V(-1, -1, 2)]
        a = polyhedra.analyse(prism)
        self.assertEqual(a["V"] - a["E"] + a["F"], 2)        # Euler still holds...
        self.assertGreater(len(a["face_sizes"]), 1)          # ...but faces are mixed (3 and 4)

    def test_square_pyramid_metric_failure(self):
        V = polyhedra.V
        pyr = [V(1, 1, 0), V(1, -1, 0), V(-1, 1, 0), V(-1, -1, 0), V(0, 0, 5)]
        checks, _ = polyhedra.metric_checks(polyhedra.analyse(pyr), "pyr")
        self.assertFalse(next(c for c in checks if c["id"] == "pyr.equal_edges")["passed"])


class TestGematria(unittest.TestCase):
    def test_vectors(self):
        for w, s, v in hebrew.TEST_VECTORS:
            self.assertEqual(hebrew.value(w, s), v, (w, s))

    def test_systems_differ_on_finals(self):
        self.assertEqual(hebrew.value("ם", "HECHRACHI"), 40)
        self.assertEqual(hebrew.value("ם", "GADOL"), 600)
        self.assertEqual(hebrew.value("ם", "KATAN"), 4)

    def test_unnormalized_input_refused(self):
        with self.assertRaises(ValueError):
            hebrew.value("שָׁלוֹם")

    def test_collision_accounting(self):
        W = ["אחד", "אהבה", "יין", "סוד", "דחא"]
        self.assertEqual(stats.collision_pairs(W, "HECHRACHI"), 3 + 1)  # {אחד,אהבה,דחא} + {יין,סוד}
        self.assertEqual(stats.anagram_pairs(W), 1)

    def test_corrections(self):
        from fractions import Fraction as F
        p = [F(1, 1000), F(9, 1000), F(39, 1000), F(41, 1000), F(42, 1000), F(60, 1000)]
        self.assertEqual(stats.bonferroni(p), [True, False, False, False, False, False])
        self.assertEqual(stats.benjamini_hochberg(p), [True, True, False, False, False, False])

    def test_null_is_seeded(self):
        a = stats.null_letter_shuffle(corpus.WORDS, "HECHRACHI", 50, 1)
        b = stats.null_letter_shuffle(corpus.WORDS, "HECHRACHI", 50, 1)
        self.assertEqual(a, b)


class TestExceptional(unittest.TestCase):
    def test_octonion_profile(self):
        self.assertFalse(cd.check_associative(3)[0])
        self.assertTrue(cd.check_alternative(3)[0])
        self.assertTrue(cd.check_composition(3)[0])

    def test_sedenion_zero_divisor(self):
        x, y = cd.find_zero_divisor(4)
        self.assertTrue(cd.is_zero(cd.mul(x, y)))
        self.assertNotEqual(cd.norm(x), 0)

    def test_derivation_dimensions(self):
        self.assertEqual([dv.derivation_dimension(n) for n in range(4)], [0, 0, 3, 14])

    def test_rank_exact(self):
        from fractions import Fraction as F
        rows = [{0: F(1), 1: F(2)}, {0: F(2), 1: F(4)}, {1: F(1)}]
        self.assertEqual(dv.rank_exact(rows, 2), 2)


if __name__ == "__main__":
    unittest.main()
