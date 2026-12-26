import json
import unittest
from fractions import Fraction as F

from research.lab import explorations as ex
from research.lab import sriyantra as sy


class TestGolden(unittest.TestCase):
    def test_golden_numbers(self):
        phi = ex.PHI
        self.assertEqual(phi * phi, phi + 1)
        self.assertEqual(1 / phi, phi - 1)
        self.assertTrue(F(1618, 1000) < phi < F(1619, 1000))
        self.assertTrue(1 - phi < 0 < 2 - phi)
        self.assertEqual(abs(1 - phi), phi - 1)

    def test_golden_yantra(self):
        self.assertTrue(all(ex.golden_result()["checks"].values()))

    def test_golden_slope_means_golden_cut(self):
        # tip on the circle, base at depth b: slope^2 = b/(1-b), so slope^2 = phi only at b = 1/phi
        for b in (F(1, 3), F(16, 25), 1 / ex.PHI):
            self.assertEqual(b * b / (b * (1 - b)) == ex.PHI, b == 1 / ex.PHI)

    def test_nudged_parameter_fails(self):
        A, m, t, s = ex.GOLDEN
        self.assertTrue(sy.broken_rules(sy.build(A, m, t, s + F(1, 10 ** 9), ex.Golden(1))))


class TestFlower(unittest.TestCase):
    def test_sizes(self):
        self.assertEqual([len(ex.flower(n)) for n in range(1, 5)], [7, 19, 37, 61])

    def test_square_roots(self):
        self.assertEqual([ex.squarefree(n) for n in (1, 12, 45, 49, 73)], [1, 3, 5, 1, 73])
        self.assertNotIn(5, ex.first_layer_roots())
        self.assertEqual(ex.shortest_direction_with_root(5), 57)

    def test_wrong_motions_are_rejected(self):
        shear = lambda z: ex._bar(z)
        cube = lambda z: ex._times(z, ex._times(z, z))
        along = lambda z: (-1 if z[1] % 2 else 1, 0)     # rows sliding along themselves
        for move in (shear, cube, along):
            self.assertFalse(all(ex.keeps_circles(move, z) for z in ex.flower(2)))

    def test_bent_flower(self):
        for k in (F(7, 4), F(2), F(3), F(11, 5)):
            self.assertTrue(ex.bend_is_exact(k))
        self.assertEqual(ex.bent_flower(F(3))[2], F(5, 4))

    def test_rank(self):
        self.assertEqual(ex.rank([{0: 1, 1: 2}, {0: 2, 1: 4}, {1: 5}]), 2)


class TestSnapshot(unittest.TestCase):
    def test_snapshot_and_renders_regenerate(self):
        doc = ex.run()
        self.assertEqual(doc["status"], "PASS")
        self.assertEqual(ex.RESULT.read_text(encoding="utf-8"), sy.dumps(doc))
        self.assertEqual(ex.GOLDEN_RENDER.read_text(encoding="utf-8"), ex.golden_svg())
        self.assertEqual(ex.FLOWER_RENDER.read_text(encoding="utf-8"), ex.flower_svg())

    def test_snapshot_is_not_a_receipt(self):
        doc = json.loads(ex.RESULT.read_text(encoding="utf-8"))
        self.assertNotIn("receipt_version", doc)
        self.assertTrue(doc["does_not_establish"])


if __name__ == "__main__":
    unittest.main()
