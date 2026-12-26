import json
import unittest
from fractions import Fraction as F

from research.lab import flower_dimensions as fd
from research.lab import sriyantra as sy


class TestLattices(unittest.TestCase):
    def test_root_counts(self):
        want = {"A2": 6, "A3": 12, "A5": 30, "D4": 24, "D6": 60, "E6": 72, "E7": 126, "E8": 240}
        for name, count in want.items():
            lat = fd.Lattice(name)
            self.assertEqual((len(lat.roots), len(lat.simple)), (count, lat.dim))
            self.assertEqual({fd.dot(r, r) for r in lat.roots}, {lat.norm})

    def test_parity_is_additive(self):
        lat = fd.Lattice("D5")
        for a in lat.roots:
            for b in lat.roots:
                s = fd.add(a, b)
                if s in lat.mask:
                    self.assertEqual(lat.mask[s], lat.mask[a] ^ lat.mask[b])

    def test_slides(self):
        counts = {n: len(fd.Lattice(n).slices()[0]) for n in ("A2", "A3", "D4", "E6", "E7", "E8")}
        self.assertEqual(counts, {"A2": 3, "A3": 7, "D4": 12, "E6": 27, "E7": 28, "E8": 0})


class TestBends(unittest.TestCase):
    def test_gap_law(self):
        lat = fd.Lattice("A3")
        slices = lat.slices()[0]
        self.assertEqual({fd.gap_product(lat, u) for _, u in slices}, {F(1, 2), F(2, 3)})
        for chi, u in slices:
            for gap in (F(1, 2), F(1), F(7, 3)):
                self.assertTrue(fd.bend_is_exact(lat, chi, u, gap))

    def test_wrong_gap_law_fails(self):
        lat = fd.Lattice("A3")
        chi, u = lat.slices()[0][0]
        self.assertFalse(fd.bend_is_exact(lat, chi, fd.times(F(9, 10), u), F(1)))


class TestPatches(unittest.TestCase):
    def test_wrong_motion_rejected(self):
        lat = fd.Lattice("D4")
        slices = lat.slices()[0]
        chi, u = slices[0]
        sign = lambda m: -1 if (m & chi).bit_count() % 2 else 1
        good = lambda v, m: fd.times(sign(m), u)
        bad = lambda v, m: fd.times(sign(m), slices[1][1])      # right layers, wrong direction
        stretch = lambda v, m: (v[0],) + (0,) * 3
        at = lat.simple[0], lat.mask[lat.simple[0]]
        self.assertTrue(fd.keeps_spheres(lat, good, *at))
        self.assertFalse(fd.keeps_spheres(lat, bad, *at))
        self.assertFalse(fd.keeps_spheres(lat, stretch, *at))

    def test_dropping_a_slide_is_noticed(self):
        lat = fd.Lattice("A3")
        centres, points = fd.patch(lat, 1)
        moves = fd.known_motions(lat, lat.slices()[0][:-1])
        self.assertLess(fd.seen_on_patch(moves, points), fd.motions_of_patch(lat, centres, points))


class TestSnapshot(unittest.TestCase):
    def test_snapshot_and_render_regenerate(self):
        doc = fd.run()
        self.assertEqual(doc["status"], "PASS")
        self.assertEqual(fd.RESULT.read_text(encoding="utf-8"), sy.dumps(doc))
        self.assertEqual(fd.RENDER.read_text(encoding="utf-8"), fd.svg())

    def test_snapshot_is_not_a_receipt(self):
        doc = json.loads(fd.RESULT.read_text(encoding="utf-8"))
        self.assertNotIn("receipt_version", doc)
        self.assertTrue(doc["does_not_establish"])


if __name__ == "__main__":
    unittest.main()
