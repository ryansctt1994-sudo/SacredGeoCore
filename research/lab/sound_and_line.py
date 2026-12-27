"""Two playful questions: what can a grid sing, and which figures are one unbroken line?

    python -m research.lab.sound_and_line            # recompute and print the result
    python -m research.lab.sound_and_line --write    # rewrite the snapshot and SVG

See docs/SOUND_AND_LINE.md.  Notes are decided exactly.  The loops use exact crossings for the
straight figures and rounded floats for the circles.
"""
from __future__ import annotations

import sys
from fractions import Fraction as F
from itertools import combinations
from math import atan2, cos, hypot, pi, sin, sqrt
from pathlib import Path

from research.lab import gate, sriyantra as sy
from research.lab.explorations import flower, squarefree

RESEARCH = Path(__file__).resolve().parents[1]
RESULT = RESEARCH / "results" / "sound_and_line_v0.1.json"
RENDER = RESEARCH / "renders" / "one_line.svg"
NOTES = {"octave 2/1": F(2), "fifth 3/2": F(3, 2), "fourth 4/3": F(4, 3), "major third 5/4": F(5, 4),
         "minor third 6/5": F(6, 5), "whole tone 9/8": F(9, 8), "harmonic seventh 7/4": F(7, 4)}


# ------------------------------------------------------------ sound
def _odd_primes(n):
    return [p for p in range(3, n + 1, 2) if n % p == 0 and all(p % q for q in range(3, p, 2))]


def _symbol(a, b, p):
    """Hilbert symbol (a, b) at an odd prime p, for squarefree integers."""
    i, j = a % p == 0, b % p == 0
    u, v = a // p if i else a, b // p if j else b
    square = lambda x: 1 if pow(x, (p - 1) // 2, p) == 1 else -1
    return (square(-1) if i and j else 1) * (square(u) if j else 1) * (square(v) if i else 1)


def can_sing(d, ratio):
    """Is the ratio a quotient of two squared distances in the grid of 1 by sqrt(d) rectangles?
    Equivalently x^2 + d y^2 = ratio z^2 has a solution (Hasse-Minkowski; the prime 2 follows
    from the others by reciprocity).  d = 3 is the Flower's triangular grid."""
    n, d = squarefree(ratio.numerator * ratio.denominator), squarefree(d)
    return all(_symbol(n, -d, p) == 1 for p in _odd_primes(n * d))


def songs():
    table = {str(d): [k for k, r in NOTES.items() if can_sing(d, r)] for d in (1, 2, 3, 5)}
    first = lambda *notes: next(d for d in range(1, 500) if squarefree(d) == d and all(can_sing(d, r) for r in notes))
    return {"notes_by_d": table, "smallest_d_with_major_chord_4_5_6": first(F(5, 4), F(3, 2)),
            "smallest_d_with_major_chord_and_octave": first(F(5, 4), F(3, 2), F(2))}


# ------------------------------------------------------------ one line
def cut(segments):
    """Cut straight segments at all crossings.  Returns the set of edges (pairs of points)."""
    edges = set()
    for p, q in segments:
        d, on = (q[0] - p[0], q[1] - p[1]), {p, q}
        for r, w in segments:
            e, g = (w[0] - r[0], w[1] - r[1]), (r[0] - p[0], r[1] - p[1])
            det = d[0] * e[1] - d[1] * e[0]
            if det:
                u, v = F(g[0] * e[1] - g[1] * e[0]) / det, F(g[0] * d[1] - g[1] * d[0]) / det
                if 0 <= u <= 1 and 0 <= v <= 1:
                    on.add((p[0] + u * d[0], p[1] + u * d[1]))
            elif g[0] * d[1] == g[1] * d[0]:
                on |= {x for x in (r, w) if min(p, q) <= x <= max(p, q)}
        row = sorted(on)
        edges |= set(zip(row, row[1:]))
    return edges


def straight(edges):
    """Edges as (start, end, points along the way) in floats."""
    out = []
    for a, b in sorted(edges):
        a, b = tuple(map(float, a)), tuple(map(float, b))
        out.append((a, b, [tuple(x + (y - x) * k / 12 for x, y in zip(a, b)) for k in range(13)]))
    return out


def yantra_edges():
    tri = sy.build(*sy.EXAMPLES["closest_to_traditional"])
    return cut([s for a, b, h in tri.values() for s in (((F(0), a), (h, b)), ((h, b), (-h, b)), ((-h, b), (F(0), a)))])


def metatron_edges():
    """Thirteen centres in lattice coordinates, every two joined."""
    around = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
    dots = [(F(0), F(0))] + [(F(k * x), F(k * y)) for x, y in around for k in (1, 2)]
    return cut(list(combinations(dots, 2)))


def flower_edges(rings=2):
    """Arcs of the circles between neighbouring crossings."""
    at = lambda x, y: (x + y / 2, y * sqrt(3) / 2)
    centres, key = [at(*c) for c in flower(rings)], lambda p: (round(p[0], 7) + 0.0, round(p[1], 7) + 0.0)
    out = []
    for a in centres:
        angles = {}
        for b in centres:
            r = hypot(b[0] - a[0], b[1] - a[1])
            if 0 < r < 2 + 1e-9:
                middle, half = atan2(b[1] - a[1], b[0] - a[0]), atan2(sqrt(max(0, 1 - r * r / 4)), r / 2)
                for t in (middle - half, middle + half):
                    angles[key((a[0] + cos(t), a[1] + sin(t)))] = t % (2 * pi)
        row = sorted(angles.items(), key=lambda e: e[1])
        for (p, s), (q, t) in zip(row, row[1:] + row[:1]):
            t += 2 * pi if t <= s else 0
            out.append((p, q, [(a[0] + cos(s + (t - s) * k / 12), a[1] + sin(s + (t - s) * k / 12)) for k in range(13)]))
    return out


def one_line(edges):
    """Join the edges at every point without crossing, then merge loops until none can merge.
    Returns the loops as lists of half edges (edge, end); an odd point makes this impossible."""
    ends = {}
    for n, (p, q, way) in enumerate(edges):
        ends.setdefault(p, []).append(((n, 0), way[1]))
        ends.setdefault(q, []).append(((n, 1), way[-2]))
    if any(len(v) % 2 for v in ends.values()):
        return None
    mate, spots = {}, []
    for p, v in sorted(ends.items()):
        # compare directions very near the point, so that touching arcs are ordered rightly
        order = [h for h, w in sorted(v, key=lambda e: atan2(e[1][1] - p[1], e[1][0] - p[0]))]
        spots.append(order)
        for a, b in zip(order[::2], order[1::2]):
            mate[a], mate[b] = b, a

    def loops():
        name, out = {}, []
        for start in sorted(mate):
            if start in name:
                continue
            walk, h = [], start
            while h not in name:
                other = (h[0], 1 - h[1])
                name[h] = name[other] = len(out)
                walk.append(h)
                h = mate[other]
            out.append(walk)
        return name, out
    name, found = loops()
    merged = True
    while len(found) > 1 and merged:
        merged = False
        for order in spots:
            place = {h: k for k, h in enumerate(order)}
            pairs = sorted({tuple(sorted((place[h], place[mate[h]]))) for h in order})
            for (a, b), (c, d) in combinations(pairs, 2):
                if name[order[a]] == name[order[c]]:
                    continue
                new = [(a, d), (b, c)] if b < c else [(a, c), (d, b)]
                trial = [x for x in pairs if x not in ((a, b), (c, d))] + [tuple(sorted(x)) for x in new]
                if any(i < k < j < m or k < i < m < j for (i, j), (k, m) in combinations(trial, 2)):
                    continue
                for i, j in new:
                    mate[order[i]], mate[order[j]] = order[j], order[i]
                name, found = loops()
                merged = True
                break
            if merged:
                break
    return found


FIGURES = {"sri_yantra": lambda: straight(yantra_edges()), "flower_of_life": flower_edges,
           "metatron_cube": lambda: straight(metatron_edges())}


def run():
    sound, lines = songs(), {}
    for name, make in FIGURES.items():
        edges, degree = make(), {}
        for p, q, _ in edges:
            degree[p], degree[q] = degree.get(p, 0) + 1, degree.get(q, 0) + 1
        loops = one_line(edges)
        lines[name] = {"points": len(degree), "edges": len(edges), "odd_points": sum(v % 2 for v in degree.values()),
                       "loops_needed": None if loops is None else len(loops),
                       "every_edge_once": loops is not None and sum(map(len, loops)) == len(edges)}
    return {
        "object_id": "LAB.SOUND.AND.LINE", "version": "0.1", "standing": "RESEARCH_SNAPSHOT_NOT_A_RECEIPT",
        "claim_type": "MATH", "sound": sound, "lines": lines,
        "does_not_establish": ["that any tradition built figures from musical ratios", "novelty",
                               "any theological, acoustic or healing claim", "independent reproduction (R2)"],
    }


def svg():
    parts = []
    for name, cx, cy, size, title in (("sri_yantra", 290, -10, 560, "Sri Yantra"), ("flower_of_life", 850, 310, 92, "Flower of Life")):
        edges = FIGURES[name]()
        walk, line = one_line(edges)[0], []
        for n, end in walk:
            way = edges[n][2][::-1] if end else edges[n][2]
            length = sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(way, way[1:])) * size
            trim = min(4, max(1, round(12 * 7 / length)))      # leave each corner early: shows the turn
            line += way[trim:13 - trim]
        line = [(cx + size * x, cy + 50 + size * y) for x, y in line]
        middle = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        for k, p in enumerate(line):
            a, b = middle(line[k - 1], p), middle(p, line[(k + 1) % len(line)])
            parts.append(f'<path d="M{a[0]:.1f} {a[1]:.1f}Q{p[0]:.1f} {p[1]:.1f} {b[0]:.1f} {b[1]:.1f}" '
                         f'stroke="hsl({360 * k // len(line)},75%,42%)"/>')
        parts.append(f'<text x="{cx}" y="28" text-anchor="middle" font-size="20" fill="#2f4858" stroke="none">{title}</text>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1140 650" width="1140" height="650" '
            'font-family="Georgia, serif" fill="none" stroke-width="2.6" stroke-linecap="round">\n<title>One line each</title>\n'
            '<rect width="100%" height="100%" fill="#fbf8f1"/>\n' + "\n".join(parts)
            + '\n<text x="570" y="636" text-anchor="middle" font-size="13" fill="#8a8172" stroke="none">'
            "Each figure is one closed line that never crosses itself. Colour runs once round the rainbow. "
            "Corners are rounded to show the turns.</text>\n</svg>\n")


def problems(doc):
    """What docs/SOUND_AND_LINE.md says about lines and chords, as conditions."""
    lines, sound = doc["lines"], doc["sound"]
    single = lambda f: f["every_edge_once"] is True and f["loops_needed"] == 1 and f["odd_points"] == 0
    return gate.unmet({
        "the Sri Yantra is one closed line": single(lines["sri_yantra"]),
        "the Flower of Life is one closed line": single(lines["flower_of_life"]),
        "Metatron's Cube is not": lines["metatron_cube"]["odd_points"] > 2,
        "the major chord first appears at d = 5": sound["smallest_d_with_major_chord_4_5_6"] == 5,
        "with the octave, at d = 71": sound["smallest_d_with_major_chord_and_octave"] == 71})


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--write"]):
        print(__doc__)
        return 2
    doc = run()

    def save():
        RESULT.write_text(sy.dumps(doc), encoding="utf-8")
        RENDER.write_text(svg(), encoding="utf-8")
    return gate.finish(sy.dumps(doc), problems(doc), save if argv else None)


if __name__ == "__main__":
    raise SystemExit(main())
