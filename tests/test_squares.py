import json
import re
import unittest
from cmath import exp as cexp
from math import atan2, cos, pi, sqrt

from research.lab import sriyantra as sy, squares as q

SNAPSHOT = json.loads(q.RESULT.read_text(encoding="utf-8"))
SPACINGS = {row["ratio"]: row for row in SNAPSHOT["two_spacings"]["rows"]}
QUARTERS = {row["share"]: row for row in SNAPSHOT["four_quarters"]["rows"]}


class TestTwoSpacings(unittest.TestCase):
    def test_rule(self):
        for name, angle in (("1", 60), ("sqrt 2", 90), ("golden", 72), ("sqrt 3", 60), ("2 cos 22.5", 45),
                            ("2 cos 15", 30)):
            self.assertAlmostEqual(q.rule(q.RATIOS[name]), angle)
            self.assertAlmostEqual(min(abs(abs(1 + cexp(1j * a * pi / 180)) - q.RATIOS[name])
                                       for a in (angle, 180 - angle)), 0)

    def test_which_stars_close_their_triangles(self):
        """Kinds of triangle, with sides 1 or the ratio, whose directions all lie in an n-fold star."""
        def kinds(ratio, n, half):                       # half: the long waves sit half a step round
            star = [cexp(2j * pi * k / n) for k in range(n)]
            star += [ratio * z * cexp(1j * pi * half / n) for z in star]
            return {tuple(sorted((round(abs(a), 6), round(abs(b), 6), round(abs(a + b), 6))))
                    for a in star for b in star if min(abs(a + b - c) for c in star) < 1e-9}
        found = [max(len(kinds(q.RATIOS[name], q.FOLD[name], half)) for half in (0, 1))
                 for name in ("2 cos 22.5", "golden", "2 cos 15")]
        self.assertEqual(found, [1, 2, 4])

    def test_names_of_known_grids(self):
        def grid(*waves):
            return [[sum(cos(2 * pi * (a * x + b * y) / q.N) for a, b in waves) for x in range(q.N)]
                    for y in range(q.N)]
        name = lambda *waves: q.name(q.harmonics(grid(*waves), (10, 10)))
        self.assertEqual(name((10, 0)), "stripes")
        self.assertEqual(name((10, 0), (0, 10)), 90)
        self.assertEqual(name((10, 0), (6, 8)), round(atan2(8, 6) * 180 / pi))
        self.assertEqual(name((10, 0), (5, 9), (-5, 9)), "six-fold")

    def test_one_pair_again(self):
        box, *sheets = q.cloth(sqrt(2), 1)
        for u, angle in zip(sheets, SPACINGS["sqrt 2"]["grown"]):
            self.assertAlmostEqual(q.name(q.harmonics(u, box)), angle, delta=1)

    def test_what_the_snapshot_says(self):
        for name, row in SPACINGS.items():
            for grown in row["grown"]:
                if isinstance(grown, int):
                    self.assertLess(abs(grown - q.rule(q.RATIOS[name])), 6)
        self.assertEqual({k: s["stars"] for k, s in SNAPSHOT["two_spacings"]["stars in a box that fits"].items()},
                         {"golden": 4, "2 cos 15": 4, "2 cos 22.5": 0})


class TestFourQuarters(unittest.TestCase):
    def test_symmetry_on_made_up_quarters(self):
        wave = lambda n, m: [[cos(n * (x + .5) * pi / 32) * m for x in range(q.WIDE)] for _ in range(q.HIGH)]
        same = q.symmetry([wave(4, 1)] * 4)                                    # four petals
        self.assertEqual((same["common"], same["turned"]), (1, 1))
        self.assertEqual(q.symmetry([wave(2, 1)] * 4)["turned"], -1)           # two petals
        self.assertEqual(q.symmetry([wave(4, m) for m in (1, -1, 1, -1)])["common"], 0)

    def test_one_view_again(self):
        settings = SNAPSHOT["four_quarters"]["settings [waves round, bias, drive, seed]"]
        for view in q.SHOWN[:1]:
            four = q.quarters(*view, .05)
            for key, value in q.symmetry(four).items():
                self.assertAlmostEqual(value, QUARTERS[.05][key][settings.index(list(view))], delta=.02)
            for row in q.assemble(four):                                       # mirrored in both axes
                for x in range(64):
                    self.assertAlmostEqual(row[x], row[63 - x], delta=.05)
                    self.assertAlmostEqual(row[x], row[31 - x], delta=.05)

    def test_what_the_snapshot_says(self):
        self.assertLess(max(QUARTERS[0]["common"]), .6)
        self.assertLess(max(QUARTERS[0]["turned"]), .2)
        self.assertEqual(min(QUARTERS[.05]["common"]), 1)
        self.assertLess(min(QUARTERS[.05]["turned"]), 0)                       # not always four-fold


class TestFiles(unittest.TestCase):
    def test_outline(self):
        disc = [[36 - (x - 10) ** 2 - (y - 9) ** 2 for x in range(20)] for y in range(20)]
        path = q.region(disc, lambda x, y: (100 * x, 100 * y))
        self.assertEqual(path.count("M"), 1)
        points = [tuple(map(float, p.split())) for p in path[1:-1].split("L")]
        area = sum(a * d - b * c for (a, b), (c, d) in zip(points, points[1:] + points[:1])) / 2
        self.assertAlmostEqual(abs(area) / 1e4, 36 * pi, delta=3)
        holed = [[-1 if (x, y) == (3, 3) else 1 for x in range(7)] for y in range(7)]
        self.assertEqual(q.region(holed, lambda x, y: (x, y)).count("M"), 2)

    def test_snapshot(self):
        self.assertEqual(SNAPSHOT["standing"], "RESEARCH_SNAPSHOT_NOT_A_RECEIPT")
        self.assertNotIn("receipt_version", SNAPSHOT)
        self.assertEqual(q.RESULT.read_text(encoding="utf-8"), sy.dumps(SNAPSHOT))

    def test_pictures_regenerate(self):
        for name, draw in q.RENDERS.items():
            old, new = (q.RESEARCH / "renders" / name).read_text(encoding="utf-8"), draw()
            number = re.compile(r"-?\d+\.?\d*")
            self.assertEqual(number.sub("#", old), number.sub("#", new))
            for x, y in zip(number.findall(old), number.findall(new)):
                self.assertAlmostEqual(float(x), float(y), delta=0.11)


if __name__ == "__main__":
    unittest.main()
