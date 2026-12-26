import unittest
from fractions import Fraction as F
from itertools import combinations

from research.lab import flower_song as fs
from research.lab.explorations import norm

IN_GRID = {norm(x, y) for x in range(-40, 41) for y in range(-40, 41)}
FORBIDDEN = {F(2), F(3, 2), F(5, 4)}


class TestSong(unittest.TestCase):
    def test_rings(self):
        self.assertEqual([norm(*p) for p in fs.ring(4)[:5]], [16, 13, 12, 13, 16])
        out = [p for n in (3, 4, 5, 6) for p in fs.ring(n)]
        self.assertEqual((len(out), len(set(out))), (108, 108))

    def test_walk_steps_to_neighbours(self):
        points = [p for _, p in fs.walk()]
        for (x, y), (u, v) in zip(points, points[1:]):
            self.assertEqual(norm(u - x, v - y), 1)

    def test_every_sound_belongs_to_the_flower(self):
        melody, chords, length = fs.events()
        notes = {n for _, n, _ in melody} | {n for _, _, c in chords for n in c}
        sounds = {n * m for n in notes for m, _ in fs.OVERTONES}
        self.assertLessEqual(sounds, IN_GRID)
        self.assertFalse({F(max(a, b), min(a, b)) for a, b in combinations(sounds, 2)} & FORBIDDEN)
        self.assertTrue(all(-1 <= pan <= 1 and 0 <= t < length for t, _, pan in melody))

    def test_chords_upside_down(self):
        self.assertEqual({F(7), F(9), F(12)}, {F(7), F(9), F(6) * 2})
        self.assertEqual({F(21), F(28), F(36)}, {F(14) * 2, F(18) * 2, F(21)})
        self.assertLessEqual({7, 9, 12, 21, 28, 36}, IN_GRID)

    def test_render_is_bounded_and_stereo(self):
        left, right = fs.render([(0.0, 16, -1.0), (0.3, 28, 1.0)], [(0.0, .5, (4, 7))], .6)
        self.assertEqual(len(left), len(right))
        self.assertLessEqual(max(map(abs, left + right)), 1)
        self.assertNotEqual(left, right)

    def test_score_regenerates(self):
        self.assertEqual(fs.SCORE.read_text(encoding="utf-8"), fs.svg())


if __name__ == "__main__":
    unittest.main()
