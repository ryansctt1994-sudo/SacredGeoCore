import json
import unittest
from fractions import Fraction
from math import sin, sqrt
from random import Random

from research.lab import mercurius as m

SNAPSHOT = json.loads(m.RESULT.read_text(encoding="utf-8"))


def laplacian(graph):
    near = m.neighbours(graph)
    return [[len(near[i]) if i == j else -(j in near[i]) for j in range(graph[0])] for i in range(graph[0])]


def times(a, v):
    return [sum(x * y for x, y in zip(row, v)) for row in a]


def rank(rows):
    rows, r = [[Fraction(x) for x in row] for row in rows], 0
    for c in range(len(rows[0])):
        p = next((i for i in range(r, len(rows)) if rows[i][c]), None)
        if p is not None:
            rows[r], rows[p] = rows[p], rows[r]
            for i in range(r + 1, len(rows)):
                f = rows[i][c] / rows[r][c]
                rows[i] = [x - f * y for x, y in zip(rows[i], rows[r])]
            r += 1
    return r


class TestShapes(unittest.TestCase):
    def test_sizes(self):
        for k in range(1, 6):
            n, links = m.flower(k)
            self.assertEqual((n, len(links)), (3 * k * (k + 1) + 1, 9 * k * k + 3 * k))
        self.assertEqual(m.square37()[0], m.flower(3)[0])
        for graph in (m.flower(3), m.square37()):
            self.assertTrue(m.connected(graph))
            self.assertEqual(len(m.neighbours(graph)[0]), max(map(len, m.neighbours(graph))))      # 0 is the centre

    def test_kinds_of_point_by_turning_and_mirroring(self):
        def copies(m_, n_):
            for _ in range(6):
                m_, n_ = -n_, m_ + n_                    # a sixth of a turn, in whole numbers
                yield m_, n_
                yield n_, m_                             # and its mirror image
        for k in range(1, 7):
            spots = [(a, b) for a in range(-k, k + 1) for b in range(-k, k + 1) if abs(a + b) <= k]
            self.assertEqual(len({min(copies(*s)) for s in spots}), m.orbits(k))

    def test_rewiring_keeps_degrees(self):
        big = m.flower(3)
        other = m.rewired(big, 5)
        self.assertEqual([len(x) for x in m.neighbours(big)], [len(x) for x in m.neighbours(other)])
        self.assertTrue(m.connected(other))
        self.assertNotEqual(big[1], other[1])


class TestDimensions(unittest.TestCase):
    def test_reach_against_fractions(self):
        small = m.flower(2)
        for graph, start in ((small, 0), (small, 5), (m.cut(small, *m.shown_cuts()), 0)):
            lap, rows = laplacian(graph), [[int(i == start) for i in range(19)]]
            for _ in range(18):
                rows.append(times(lap, rows[-1]))
            self.assertEqual(rank(rows), m.reach(graph, start))

    def test_every_cut_in_whole_numbers(self):
        small = m.flower(2)
        links = sorted(small[1])

        def exact(cuts):
            lap, v, rows = laplacian(m.cut(small, *cuts)), [int(i == 0) for i in range(19)], []
            for _ in range(19):
                rows.append(v)
                v = times(lap, v)
            r, last = 0, 1                                       # elimination without fractions (Bareiss)
            for c in range(19):
                p = next((i for i in range(r, 19) if rows[i][c]), None)
                if p is not None:
                    rows[r], rows[p] = rows[p], rows[r]
                    for i in range(r + 1, 19):
                        f = rows[i][c]
                        rows[i] = [(rows[r][c] * x - f * y) // last for x, y in zip(rows[i], rows[r])]
                    last, r = rows[r][c], r + 1
            return r
        found = SNAPSHOT["dimensions"]["19-point Flower"]
        self.assertEqual(exact(()), 4)
        self.assertEqual(m.tally([exact((e,)) for e in links]),
                         found["from the centre after one cut, by number of cuts"])
        self.assertEqual(m.tally([exact(pair) for pair in m.combinations(links, 2)]),
                         found["from the centre after two cuts, by number of pairs"])

    def test_square_of_the_two_halves(self):
        lap, k = laplacian(m.flower(2)), 3
        n = len(lap)
        h = [row + [k * (i == j) for j in range(n)] for i, row in enumerate(lap)] + \
            [[k * (i == j) for j in range(n)] + [-x for x in row] for i, row in enumerate(lap)]
        square = [times(lap, row) for row in lap]                    # L is symmetric
        for i in range(2 * n):
            for j, x in enumerate(times(h, h[i])):
                same = i // n == j // n
                self.assertEqual(x, (square[i % n][j % n] + k * k * (i == j)) if same else 0)

    def test_snapshot(self):
        self.assertEqual(json.loads(json.dumps(m.dimensions())), SNAPSHOT["dimensions"])


class TestWaves(unittest.TestCase):
    def test_trace_of_inverse(self):
        self.assertAlmostEqual(m.trace_of_inverse([[2, 1j], [-1j, 2]]), 4 / 3)

    def test_capacity_against_running_the_wave(self):
        """Step the state itself, with exp(-iH) from its power series, and add up the delays one by one."""
        graph = m.cut(m.flower(1), (0, 1))
        n, scale = graph[0], graph[0] / (2 * len(graph[1]))
        lap = [[scale * x for x in row] for row in laplacian(graph)]
        state, past = [complex(i == 0) for i in range(2 * n)], []
        for _ in range(500):
            past.append(state)
            term, total = state, state
            for order in range(1, 40):
                up, down = times(lap, term[:n]), times(lap, term[n:])
                term = [-1j / order * (a + m.KAPPA * b) for a, b in zip(up, term[n:])] + \
                       [-1j / order * (m.KAPPA * a - b) for a, b in zip(term[:n], down)]
                total = [a + b for a, b in zip(total, term)]
            state = [m.KEEP * x for x in total]
        for noise, found in zip(m.NOISES, m.capacity(m.modes(graph))):
            nu = noise ** 2 * sum(m.KEEP ** (2 * k) for k in range(500))
            c = [[sum(v[i] * v[j].conjugate() for v in past) + nu * (i == j) for j in range(2 * n)]
                 for i in range(2 * n)]
            self.assertAlmostEqual(found, 2 * n - nu * m.trace_of_inverse(c), places=5)

    def test_share_that_crosses(self):
        """One pattern in two halves is a 2 by 2 problem; try many times and compare with the bound."""
        lam, k = 1.3, 0.5
        w = sqrt(lam ** 2 + k ** 2)
        most = max(abs(k / w * sin(w * t / 100)) ** 2 for t in range(2000))      # exp(-iHt) = cos wt - i H/w sin wt
        self.assertAlmostEqual(most, k ** 2 / (lam ** 2 + k ** 2), places=3)
        self.assertEqual(m.crossing(m.flower(3)),
                         SNAPSHOT["roughest pattern of the 37-point Flower: share that crosses"])

    def test_snapshot(self):
        rows = SNAPSHOT["wave memory, 37 points"]
        for name, graph in m.shapes()[:2]:
            for noise, value in zip(m.NOISES, m.capacity(m.modes(graph))):
                self.assertAlmostEqual(value, rows[name][f"noise {noise}"]["mean"], delta=.011)


class TestDreams(unittest.TestCase):
    def test_a_few_memories_are_kept(self):
        rng, w = Random(1), [[0] * m.CELLS for _ in range(m.CELLS)]
        kept = [[rng.choice((-1, 1)) for _ in range(m.CELLS)] for _ in range(2)]
        for s in kept:
            m.store(w, s, m.WEIGHT)
        self.assertEqual(m.recalled(w, kept, 1), 2)
        self.assertTrue(all(w[i][j] == w[j][i] and w[i][i] == 0 for i in range(m.CELLS) for j in range(m.CELLS)))
        end = m.settle(w, [rng.choice((-1, 1)) for _ in range(m.CELLS)], rng)
        self.assertTrue(all(h * x >= 0 for h, x in zip(times(w, end), end)))

    def test_one_seed(self):
        weak, strong = m.sleep(("weaken", 11)), m.sleep(("strengthen", 11))
        best = m.DREAMS.index(SNAPSHOT["dreams"]["chosen on seeds 1-10"])
        self.assertGreater(weak[best], weak[0])
        self.assertLess(strong[best], strong[0])


class TestPicture(unittest.TestCase):
    def test_picture_is_current(self):
        self.assertEqual((m.RESEARCH / "renders" / "mercurius.svg").read_text(encoding="utf-8"), m.svg(SNAPSHOT))


if __name__ == "__main__":
    unittest.main()
