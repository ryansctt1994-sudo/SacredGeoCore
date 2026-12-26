import json
import re
import unittest
from cmath import exp as cexp, phase
from math import cosh, exp, pi, sin, sqrt

from research.lab import sriyantra as sy, vision as v

SNAPSHOT = json.loads(v.RESULT.read_text(encoding="utf-8"))
PHI = (1 + sqrt(5)) / 2


class TestSheet(unittest.TestCase):
    def test_fft_against_the_definition(self):
        a = [complex(k * k % 7, k % 3) for k in range(8)]
        for k, value in enumerate(v.fft(a)):
            self.assertAlmostEqual(value, sum(x * cexp(-2j * pi * k * j / 8) for j, x in enumerate(a)))

    def test_coupling(self):
        filt = v.coupling()
        self.assertAlmostEqual(filt[0][0], 0)
        self.assertAlmostEqual(filt[0][v.WAVES], 1)
        self.assertAlmostEqual(filt[v.WAVES // 2][0], 1)
        self.assertAlmostEqual(max(map(max, filt)), 1)

    def test_measures_on_known_grids(self):
        square = [(8 * x, 8 * y) for x in range(8) for y in range(4)]
        self.assertAlmostEqual(v.fold(square, 4), 1)
        waves = [[sin(2 * pi * 4 * x / v.W) * sin(2 * pi * 2 * y / v.H) for x in range(v.W)] for y in range(v.H)]
        self.assertEqual((v.islands(waves), len(v.tops(waves))), (16, 16))

    def test_shown_sheets_match_the_snapshot(self):
        rows = {(r["drive"], r["bias"]): r for r in SNAPSHOT["simulation"]["rows"]}
        for (bias, drive, seed), u in zip(v.SHOWN[:2], v.grow(*v.SHOWN[:2])):
            found = v.measure(u)
            for key, value in found.items():
                self.assertAlmostEqual(value, rows[drive, bias][key][seed - 1], delta=0.02)

    def test_what_the_snapshot_says(self):
        for row in SNAPSHOT["simulation"]["rows"]:
            if row["bias"] == 0:
                self.assertLess(max(row["islands"]), 20)                       # stripes
            if row["bias"] >= 0.5 and row["drive"] == 1.1:
                self.assertGreater(min(row["islands"]), 35)                    # dots
                for six, four in zip(row["sixness"], row["fourness"]):
                    self.assertGreater(six, 0.55)
                    self.assertGreater(six, four)


class TestSwellingFlower(unittest.TestCase):
    def test_circles_pass_through_six_neighbours(self):
        for p, q in ((5, 0), (6, 0), (7, 0), (12, 0), (48, 0), (3, 5), (5, 8), (8, 13)):
            a, b = v.swell(p, q)
            self.assertLess(v.error(a, b), 1e-9)
            self.assertLess(abs(cexp(p * a + q * b) - 1), 1e-9)                # closes after one turn

    def test_circles_touch_in_three_pairs_at_every_point(self):
        for p, q in ((5, 0), (12, 0), (5, 8)):
            a, b = v.swell(p, q)
            c, r = v.circle_of(a, b)
            towards = [c * z - 1 for z in v.neighbours(a, b)]
            for i, z in enumerate(v.neighbours(a, b)):
                self.assertAlmostEqual(abs(towards[i]), abs(z) * r)            # the point 1 is on it
                self.assertAlmostEqual(sin(phase(towards[i]) - phase(towards[i - 3])), 0)

    def test_golden_and_six(self):
        self.assertAlmostEqual(cosh(v.swell(5, 0)[1].real), PHI ** 2)
        self.assertAlmostEqual(exp(-v.swell(6, 0)[1].real), sqrt(2) + sqrt(3))

    def test_swelling_is_the_old_motion(self):
        big, small = v.as_motion(1e-1), v.as_motion(1e-2)
        self.assertLess(small, 1e-3)
        self.assertAlmostEqual(big / small, 100, delta=2)


class TestFiles(unittest.TestCase):
    def test_snapshot(self):
        self.assertEqual(SNAPSHOT["standing"], "RESEARCH_SNAPSHOT_NOT_A_RECEIPT")
        self.assertNotIn("receipt_version", SNAPSHOT)
        self.assertEqual(v.RESULT.read_text(encoding="utf-8"), sy.dumps(SNAPSHOT))

    def test_pictures_regenerate(self):
        for name, draw in v.RENDERS.items():
            old, new = (v.RESEARCH / "renders" / name).read_text(encoding="utf-8"), draw()
            number = re.compile(r"-?\d+\.?\d*")
            self.assertEqual(number.sub("#", old), number.sub("#", new))
            for x, y in zip(number.findall(old), number.findall(new)):
                self.assertAlmostEqual(float(x), float(y), delta=0.11)


if __name__ == "__main__":
    unittest.main()
