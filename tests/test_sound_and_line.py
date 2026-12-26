import unittest
from fractions import Fraction as F

from research.lab import sound_and_line as sl
from research.lab import sriyantra as sy


class TestSound(unittest.TestCase):
    def test_notes_against_brute_force(self):
        for d in (1, 2, 3, 5, 6, 71):
            found = {x * x + d * y * y for x in range(60) for y in range(60)} - {0}
            for r in sl.NOTES.values():
                hit = any(n % r.denominator == 0 and n // r.denominator * r.numerator in found for n in found)
                self.assertEqual(hit, sl.can_sing(d, r), (d, r))

    def test_major_chord_rectangle(self):
        self.assertEqual([2 * 2, 5 * 1, 1 + 5], [4, 5, 6])
        self.assertEqual(sl.songs()["smallest_d_with_major_chord_4_5_6"], 5)


class TestLine(unittest.TestCase):
    def test_joins_never_cross_and_use_every_edge(self):
        for name in ("sri_yantra", "flower_of_life"):
            edges = sl.FIGURES[name]()
            loops = sl.one_line(edges)
            self.assertEqual(len(loops), 1)
            self.assertEqual(sorted(n for n, _ in loops[0]), list(range(len(edges))))

    def test_simple_cases(self):
        square = lambda x: [((F(x + a), F(b)), (F(x + c), F(d))) for a, b, c, d in
                            ((0, 0, 2, 0), (2, 0, 2, 2), (2, 2, 0, 2), (0, 2, 0, 0))]
        self.assertEqual(len(sl.one_line(sl.straight(sl.cut(square(0) + square(5))))), 2)   # not connected
        self.assertIsNone(sl.one_line(sl.straight(sl.cut([((F(0), F(0)), (F(1), F(0)))]))))  # loose ends

    def test_metatron_loose_ends(self):
        doc = sl.run()["lines"]["metatron_cube"]
        self.assertEqual((doc["odd_points"], doc["loops_needed"]), (6, None))


class TestSnapshot(unittest.TestCase):
    def test_snapshot_and_render_regenerate(self):
        doc = sl.run()
        self.assertEqual(sl.RESULT.read_text(encoding="utf-8"), sy.dumps(doc))
        self.assertEqual(sl.RENDER.read_text(encoding="utf-8"), sl.svg())
        self.assertNotIn("receipt_version", doc)


if __name__ == "__main__":
    unittest.main()
