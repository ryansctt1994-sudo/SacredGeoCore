import json
import unittest
import unittest.mock
from itertools import product

from research.lab import e8_rigid as e, flower_dimensions as fd
from research.lab.flower_dimensions import add, dot, times


class TestE8Rigid(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = e.run()
        cls.lattices = {name: fd.Lattice(name) for name in e.NAMES}

    def test_snapshot_is_current_and_passes(self):
        self.assertEqual(json.loads(e.RESULT.read_text(encoding="utf-8")), self.doc)
        self.assertEqual(self.doc["status"], "PASS")

    def test_only_e8_has_no_slides(self):
        table = self.doc["lattices"]
        self.assertEqual([n for n, v in table.items() if v["slides"] == 0], ["E8"])
        self.assertEqual([n for n, v in table.items() if v["determinant"] == 1], ["E8"])
        self.assertEqual({n: table[n]["slides"] for n in ("A3", "A5", "D4", "D6", "E6", "E7")},
                         {"A3": 7, "A5": 31, "D4": 12, "D6": 38, "E6": 27, "E7": 28})

    def test_243_spheres(self):
        pieces = self.doc["motions_of_pieces"]
        self.assertEqual([v["motions"] for v in pieces.values()], [64, 53, 46, 45])

    def test_two_other_spheres_do_as_well_and_an_opposite_pair_does_not(self):
        lat = self.lattices["E8"]
        shell, zero = e.second_shell(lat), (0,) * 8
        p = shell[500]
        q = next(x for x in shell[700:] if dot(x, p))
        counts = [m for m, _ in e.motions(lat, [[zero, *lat.roots], [p, times(-1, p)], [q]])]
        self.assertEqual(counts, [53, 46, 45])

    def test_fact_0_common_neighbours(self):
        for name in ("A3", "A5", "D4", "D6", "E6"):
            roots = self.lattices[name].roots
            near = {r: {s for s in roots if dot(r, s)} for r in roots}
            self.assertTrue(all(near[a] & near[b] for a in roots for b in roots), name)

    def test_minuscule_by_brute_force(self):
        for name in ("A3", "D4", "D5"):
            lat = self.lattices[name]
            rows = e.coordinates(lat).values()
            brute = {u for u in product((-1, 0, 1), repeat=lat.dim) if any(u) and all(abs(dot(c, u)) <= 1 for c in rows)}
            self.assertEqual(set(e.minuscule(lat)), brute)

    def test_edge_motion_check_can_fail(self):
        lat = self.lattices["E8"]
        self.assertTrue(e.edge_motion_holds(lat, lat.roots[17]))
        with unittest.mock.patch.object(e, "times", lambda k, a: times(k + 1, a)):
            self.assertFalse(e.edge_motion_holds(lat, lat.roots[17]))

    def test_elimination_gives_the_rank(self):
        rows = [{0: 1, 2: 5}, {1: 7, 2: 1}, {0: 2, 1: 7, 2: 11}, {2: 1008, 0: 3}, {}]
        full = e.Elimination()
        for row in rows:
            full.add(row)
        self.assertEqual(len(full.pivots), 3)
        few = e.Elimination()
        for row in rows[:3]:
            few.add(row)
        self.assertEqual(len(few.pivots), 2)

    def test_limbs_cannot_overflow(self):
        columns = 9 * 245
        self.assertLess(e.PRIME + columns * (e.PRIME - 1) ** 2, 1 << e.LIMB)

    def test_relations_are_relations(self):
        lat = self.lattices["D4"]
        members = [(i, lat.dual(r)) for i, r in enumerate(lat.roots)]
        pinned, rows = e.relations(members)
        self.assertTrue(pinned)
        self.assertEqual(len(rows), len(lat.roots) - 4)
        for row in rows:                                 # rho column holds x_i, so sum x_i e_i must vanish
            total = (0,) * 4
            for i, step in members:
                total = add(total, times(row.get(5 * i + 4, 0), step))
            self.assertTrue(all(x % e.PRIME == 0 for x in total))


if __name__ == "__main__":
    unittest.main()
