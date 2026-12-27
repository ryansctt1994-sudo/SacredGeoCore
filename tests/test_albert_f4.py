import json
import unittest
from fractions import Fraction

from research.lab import albert_f4 as f, sriyantra as sy

SNAPSHOT = json.loads(f.RESULT.read_text(encoding="utf-8"))


class TestAlbertF4(unittest.TestCase):
    def test_identity_matrix_is_the_unit(self):
        twice = {}
        for m in f.multiplications()[:3]:                      # the three diagonal matrices add up to 1
            for k, v in m.items():
                twice[k] = twice.get(k, 0) + v
        self.assertEqual(f.tidy(twice), {(i, i): 2 for i in range(f.DIM)})

    def test_product_commutes(self):
        L = f.multiplications()
        for i in range(f.DIM):
            for (k, j), v in L[i].items():
                self.assertEqual(L[j].get((k, i)), v)

    def test_multiplication_is_not_a_derivation(self):
        self.assertFalse(f.is_derivation(f.multiplications()[5]))

    def test_structure_constants_rebuild_brackets_and_obey_jacobi(self):
        D, ad = f.basis(), f.structure()
        for a, b in ((0, 1), (7, 30), (51, 12)):
            total = {}
            for (c, k), v in ad[a].items():
                if k == b:
                    for key, x in D[c].items():
                        total[key] = total.get(key, 0) + v * x
            self.assertEqual(f.tidy(total), f.bracket(D[a], D[b]))
            both = {}
            for (c, k), v in ad[a].items():
                if k == b:
                    for key, x in ad[c].items():
                        both[key] = both.get(key, 0) + v * x
            self.assertEqual(f.tidy(both), f.bracket(ad[a], ad[b]))

    def test_pivots(self):
        self.assertEqual(f.pivots([[-2, 1], [1, -2]]), [-2, Fraction(-3, 2)])
        self.assertGreater(f.pivots([[-1, 2], [2, -1]])[1], 0)

    def test_whole_argument_matches_the_snapshot(self):
        self.assertEqual(f.RESULT.read_text(encoding="utf-8"), sy.dumps(f.run()))
        self.assertEqual(SNAPSHOT["derivations"], {"independent ones found": 52, "at most": 52,
                                                   "all of them obey the product rule": True})
        self.assertEqual(SNAPSHOT["killing form"], {"negative pivots": 52, "of": 52})
        self.assertEqual(SNAPSHOT["commuting with one element, at most"], 4)
        self.assertEqual(SNAPSHOT["standing"], "RESEARCH_SNAPSHOT_NOT_A_RECEIPT")
        self.assertNotIn("receipt_version", SNAPSHOT)


if __name__ == "__main__":
    unittest.main()
