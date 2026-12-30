import json
import unittest
from math import sqrt
from random import Random

from research.lab import mercurius as me, roles as r

SNAPSHOT = json.loads(r.RESULT.read_text(encoding="utf-8"))


class TestHearing(unittest.TestCase):
    def test_wave_step_against_the_modes(self):
        """The share of a wave found in the starting half after one step, worked out from the modes instead."""
        graph = me.flower(1)
        near, n = me.neighbours(graph), graph[0]
        psi = r.wave_step(near, n / (2 * len(graph[1])), [complex(i == 0) for i in range(2 * n)])
        self.assertAlmostEqual(sum(abs(z) ** 2 for z in psi), me.KEEP ** 2)       # nothing is lost but the fading
        expected = 0
        from cmath import cos, sin
        for lam, share in me.modes(graph):
            w = sqrt(lam ** 2 + me.KAPPA ** 2)
            expected += share[0] * (cos(w) - 1j * lam / w * sin(w))
        self.assertAlmostEqual(psi[0], me.KEEP * expected)

    def test_copies_hear_the_same_and_everyone_equally_loud(self):
        heard, kind = r.hearing(me.flower(3), 1), r.kinds()
        self.assertEqual(sorted(kind.count(k) for k in range(6)), [1, 6, 6, 6, 6, 12])
        for event in heard:
            for i in range(37):
                for a, b in zip(event[i], event[kind.index(kind[i])]):
                    self.assertAlmostEqual(a, b)
        for i in range(37):
            self.assertAlmostEqual(sum(x * x for event in heard for x in event[i]) / r.EVENTS, 1)


class TestLiving(unittest.TestCase):
    def test_learning_step(self):
        """One point, one kind of event, by hand: w + 0.05 r x, then length 1."""
        mind, x = r.newborn(1), (1.0, 0.0, 0.0, 0.0)
        r.live([[0]], [[x]] * r.EVENTS, mind, Random(1), 1, False, noise=0)
        size = sqrt(.525 ** 2 + 3 * .25)
        for a, b in zip(mind[0][0], (.525 / size, .5 / size, .5 / size, .5 / size)):
            self.assertAlmostEqual(a, b)

    def test_only_winners_learn_and_everybody_gets_a_turn(self):
        near, heard = r.setting("Flower", 101, False)
        mind = r.newborn(37)
        r.live(near, heard, mind, Random(1), 1, True)
        moved = [i for i, w in enumerate(mind[0]) if w != r.START]
        for i in moved:
            self.assertGreater(mind[1][i], 0)                                     # the winner's handicap rises
        for i in set(range(37)) - set(moved):
            self.assertTrue(mind[1][i] < 0 or max(r.responses(mind[0], heard[0])) >= 0)
        r.live(near, heard, mind, Random(2), 3000, True)
        self.assertLess(max(map(abs, mind[1])), 3)            # handicaps stay put only if wins are one in six

    def test_measures(self):
        a, b = [[1, -1, 0], [2, 0, -2]], [[2, -2, 0], [-1, 0, 1]]
        self.assertAlmostEqual(r.alike(a, a), 1)
        self.assertAlmostEqual(r.alike(a, b), 0)                                  # one the same, one opposite
        self.assertEqual(r.alike([[0, 0]], [[0, 0]]), 1)                          # both silent
        self.assertEqual(r.alike([[0, 0]], [[1, -1]]), 0)
        self.assertEqual(r.different([[0, 0, 0, 1], [0, 0, 1e-6, 1], [1, 0, 0, 0]]), 2)


class TestSnapshot(unittest.TestCase):
    def test_symmetry_cannot_be_learned_away(self):
        for world in (1, 2):
            found = r.nudge(world)
            self.assertEqual(found["learning"], [6] * 7)
            both = found["learning and competition"]
            self.assertEqual(both[0], 6)
            self.assertEqual([n > 6 for n in both[1:]], [False, False, True, False, False, True])

    def test_nudged_kinds_are_those_linked_to_a_copy(self):
        near, kind = me.neighbours(me.flower(3)), r.kinds()
        self.assertEqual([any(kind[j] == k for j in near[kind.index(k)]) for k in range(6)],
                         [False, False, True, False, False, True])

    def test_verdicts_follow_from_the_counts(self):
        guesses = {name[0]: row for name, row in SNAPSHOT["guesses"].items()}
        for k in "1345":
            counts = guesses[k]["worlds"]
            least = min(counts.values()) if isinstance(counts, dict) else counts
            self.assertEqual(guesses[k]["holds"], least >= 16)

    def test_favourites_and_picture(self):
        shown = SNAPSHOT["favourite events in world 21, three lives with competition"]
        self.assertEqual(r.favourites(True), shown["same place"])
        self.assertEqual((r.RESEARCH / "renders" / "roles.svg").read_text(encoding="utf-8"), r.svg(SNAPSHOT))


if __name__ == "__main__":
    unittest.main()
