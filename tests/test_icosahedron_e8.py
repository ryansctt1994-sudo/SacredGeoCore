import json
import unittest
from fractions import Fraction as F
from itertools import combinations, permutations, product

from research.lab import icosahedron_e8 as e8


def textbook_icosians():
    """The 120 icosians from the closed formula, not from the icosahedron:
    8 units, 16 with entries +-1/2, and 96 even permutations of (0, 1, 1/phi, phi)/2."""
    zero, inverse, phi = (0, 0), (-1, 1), (0, 1)
    out = set()
    for i, s in product(range(4), (2, -2)):
        out.add(tuple((s, 0) if j == i else zero for j in range(4)))
    out |= {tuple((s, 0) for s in signs) for signs in product((1, -1), repeat=4)}
    for p in permutations(range(4)):
        if sum(p[i] > p[j] for i, j in combinations(range(4), 2)) % 2 == 0:
            for a, b, c in product((1, -1), repeat=3):
                values = (zero, (a, 0), tuple(b * x for x in inverse), tuple(c * x for x in phi))
                q = [None] * 4
                for value, place in zip(values, p):
                    q[place] = value
                out.add(tuple(q))
    return out


def mirrored(units):
    """Swap two imaginary axes: turns even permutations into odd ones."""
    return {(q[0], q[2], q[1], q[3]) for q in units}


def standard_e8():
    """The usual coordinates, doubled: +-e_i +-e_j, and half-odd vectors with even sign."""
    out = []
    for i, j in combinations(range(8), 2):
        for a, b in product((2, -2), repeat=2):
            out.append(tuple(a if k == i else b if k == j else 0 for k in range(8)))
    out += [v for v in product((1, -1), repeat=8) if v.count(-1) % 2 == 0]
    return out


class TestIcosahedronToE8(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vertices = e8.icosahedron()
        cls.units = e8.generate([e8.fifth_turn(v) for v in cls.vertices[:3]])
        cls.roots, cls.simple, cls.cartan, _ = e8.describe(cls.units)

    def test_group_matches_the_textbook_formula(self):
        # The two conventions differ only by which mirror image of the icosahedron is used.
        book = textbook_icosians()
        self.assertEqual(len(book), 120)
        self.assertIn(set(self.units), (book, mirrored(book)))

    def test_rotations_preserve_the_icosahedron(self):
        for q in self.units:
            self.assertEqual({e8.rotate(q, v) for v in self.vertices}, set(self.vertices))

    def test_inner_products_match_standard_e8(self):
        def profile(vectors, inner):
            return {tuple(sorted(inner(a, b) for b in vectors)) for a in vectors}
        ours = profile(self.roots, e8.form)
        book = profile(standard_e8(), lambda a, b: sum(x * y for x, y in zip(a, b)) // 4)
        self.assertEqual(ours, book)
        self.assertEqual(len(ours), 1)
        row = next(iter(ours))
        self.assertEqual([row.count(k) for k in (-2, -1, 0, 1, 2)], [1, 56, 126, 56, 1])

    def test_ordinary_length_would_not_give_a_root_system(self):
        # Control: with phi treated as a real number the two shells differ in length.
        self.assertNotEqual(e8.hdot(e8.ONE, e8.ONE), e8.hdot(e8.over_phi(e8.ONE), e8.over_phi(e8.ONE)))

    def test_without_the_golden_copy_reflections_do_not_close(self):
        self.assertTrue(e8.is_root_system(self.roots))
        self.assertFalse(e8.is_root_system(self.units))
        self.assertFalse(e8.is_root_system(self.roots[:-1]))


class TestTools(unittest.TestCase):
    @staticmethod
    def path(n, extra=()):
        m = [[2 if i == j else -int(abs(i - j) == 1) for j in range(n)] for i in range(n)]
        for i, j in extra:
            m[i][j] = m[j][i] = -1 if m[i][j] == 0 else 0
        return m

    def test_dynkin_names_and_determinants(self):
        # Branch the last node onto node k of the path 0..n-2.
        branch = lambda n, k: self.path(n, [(n - 2, n - 1), (k, n - 1)])
        for matrix, name, det in ((self.path(4), "A4", 5), (branch(6, 1), "D6", 4),
                                  (branch(6, 2), "E6", 3), (branch(7, 2), "E7", 2), (branch(8, 2), "E8", 1)):
            with self.subTest(name=name):
                self.assertEqual(e8.dynkin_type(matrix), name)
                self.assertEqual(e8.determinant(matrix), det)

    def test_affine_and_cyclic_diagrams_rejected(self):
        affine_e8 = self.path(9, [(7, 8), (2, 8)])
        cycle = self.path(5, [(0, 4)])
        for bad in (affine_e8, cycle):
            with self.assertRaises(ValueError):
                e8.dynkin_type(bad)

    def test_lattice_count_against_known_lattices(self):
        self.assertEqual(e8.count_by_norm([[1, 0], [0, 1]], 5), {"1": 4, "2": 4, "4": 4, "5": 8})
        d4 = self.path(4, [(2, 3), (1, 3)])
        self.assertEqual(e8.count_by_norm(d4, 4), {"2": 24, "4": 24})

    def test_characteristic_polynomial(self):
        self.assertEqual(e8.characteristic_polynomial([[F(0), F(-1)], [F(1), F(0)]]), [1, 0, 1])


class TestSnapshot(unittest.TestCase):
    def test_snapshot_and_render_regenerate(self):
        doc = e8.run()
        self.assertEqual(doc["status"], "PASS")
        self.assertEqual(e8.RESULT.read_text(encoding="utf-8"), e8.dumps(doc))
        self.assertEqual(e8.RENDER.read_text(encoding="utf-8"), e8.svg())

    def test_snapshot_is_not_a_receipt(self):
        doc = json.loads(e8.RESULT.read_text(encoding="utf-8"))
        self.assertNotIn("receipt_version", doc)
        self.assertTrue(doc["does_not_establish"])


if __name__ == "__main__":
    unittest.main()
