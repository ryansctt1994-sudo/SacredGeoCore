"""Exact Sri Yantras whose every coordinate is a rational number.

    python -m research.lab.sriyantra            # recompute and print the result
    python -m research.lab.sriyantra --write    # rewrite the snapshot and SVG

Exact arithmetic throughout; floats appear only in the SVG render.

The circle has diameter 1.  x is the depth below its top point, y the distance
from the vertical axis.  A triangle is (apex, base, half_width): the apex depth,
the base depth and half the base length.  Triangles are numbered 1..9 by base
depth; 1-5 point down, 6-9 point up.  The rules are those of A. Chiodo (2021),
doi:10.5802/crmath.163.  See docs/SRI_YANTRA.md for the derivation.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from fractions import Fraction as F
from functools import cmp_to_key
from math import isqrt, lcm
from pathlib import Path

from research.lab import gate

RESEARCH = Path(__file__).resolve().parents[1]
RESULT = RESEARCH / "results" / "sriyantra_v0.1.json"
RENDER = RESEARCH / "renders" / "sriyantra_exact.svg"

# (i) triangles 3 and 7 are inscribed in the circle
INSCRIBED = (3, 7)
# (ii) the apex of the first is the base midpoint of the second
APEX_ON_BASE = ((8, 1), (6, 2), (9, 3), (1, 6), (5, 7), (4, 8), (2, 9))
# (iii) leg of the first, base of the second and leg of the third share a point
CONCURRENT = ((1, 2, 7), (2, 3, 7), (1, 3, 8), (1, 4, 6), (1, 5, 9), (4, 6, 9),
              (2, 7, 9), (3, 7, 8), (3, 8, 9), (4, 4, 8), (5, 5, 6), (2, 6, 6))

# name: (A, m, t, s, rho); found by a search that is not part of this file
EXAMPLES = {
    "closest_to_traditional": (F(5, 9), F(18, 41), F(41, 27), F(533, 3681), F(9, 7)),
    "small_numbers": (F(1, 2), F(3, 8), F(8, 5), F(2, 15), F(4, 3)),
    "matching_large_triangles": (F(9, 16), F(103, 242), F(297, 148), F(5106321, 27271664), F(4, 3)),
}


def equation(A, m, t, s):
    """Zero exactly when the nine triangles close up."""
    return (t * (A + m * t) * (s + A * A) * (1 + (1 - m) * t)
            - (t - s) * (t * (1 + A * m) + 2 * A * A) * (m * t - s - t * s * (1 - m) ** 2))


def leg(triangle, x):
    """Distance from the axis to the leg line at depth x."""
    apex, base, half = triangle
    return half * (x - apex) / (base - apex)


def _through(apex, x, y):
    """A leg line from an apex on the axis through (x, y)."""
    return (apex, x, y)


def _meet(p, q):
    """Depth at which two leg lines cross."""
    a, b = p[2] / (p[1] - p[0]), q[2] / (q[1] - q[0])
    return (a * p[0] - b * q[0]) / (a - b)


def build(A, m, t, s, rho):
    """Nine triangles from the parameters.  Every rule except (1,4,6) holds by
    construction; that last one holds exactly when equation(A, m, t, s) == 0."""
    a2 = A * A
    depth = lambda X: rho * rho * X / (1 + rho * rho * X)
    p, q = depth(a2), depth(a2 + (1 - a2) * t / (1 + t))
    r, z = depth(F(1)), depth(a2 + (1 - a2) * s / (1 + s))
    e = depth(a2 * (1 - A * m) / (a2 - A * m))
    t3 = (F(1), p, rho * A / (1 + rho * rho * a2))
    t7 = (F(0), r, rho / (1 + rho * rho))
    l2 = _through(e, p, leg(t7, p))
    l9 = _through(p, r, leg(l2, r))
    b8 = _meet(t3, l9)
    l4 = _through(b8, q, leg(l9, q))
    y3, y4 = leg(t3, r), leg(l4, z)
    b1 = r - y3 * (r - z) / (y3 - y4)
    l8 = _through(b1, r, y3)
    l1 = _through(q, p, leg(l8, p))
    b2 = _meet(l1, t7)
    t6 = (b2, q, leg(l2, q))
    b5 = _meet(l1, l9)
    cut = lambda line, base: (line[0], base, leg(line, base))
    return {1: cut(l1, b1), 2: cut(l2, b2), 3: t3, 4: cut(l4, z), 5: (r, b5, leg(t6, b5)),
            6: t6, 7: t7, 8: cut(l8, b8), 9: cut(l9, e)}


def broken_rules(tri):
    """Every rule that fails, tested only on the finished triangles."""
    bad = []
    for i in INSCRIBED:
        apex, base, half = tri[i]
        if half ** 2 != base * (1 - base) or apex != (1 if i <= 5 else 0):
            bad.append(("circle", i))
    for i, j in APEX_ON_BASE:
        if tri[i][0] != tri[j][1]:
            bad.append(("apex", i, j))
    for i, j, k in CONCURRENT:
        x = tri[j][1]
        if leg(tri[i], x) != leg(tri[k], x):
            bad.append(("concurrent", i, j, k))
    return bad


def well_formed(tri):
    """Bases in order inside the circle, triangles 1-5 down and 6-9 up, every corner
    inside or on the circle, and every shared point on the sides, not their extensions."""
    bases = [F(0)] + [tri[i][1] for i in range(1, 10)] + [F(1)]
    if any(a >= b for a, b in zip(bases, bases[1:])):
        return False
    for i, (apex, base, half) in tri.items():
        if half <= 0 or (apex > base) != (i <= 5) or half ** 2 > base * (1 - base):
            return False
    for i, j, k in CONCURRENT:
        x = tri[j][1]
        if not 0 < leg(tri[i], x) <= tri[j][2]:
            return False
        if any(not min(tri[n][:2]) <= x <= max(tri[n][:2]) for n in (i, k)):
            return False
    return True


def small_regions(tri, places=None):
    """Cut the disc along all 27 sides.  Returns two counters {number of corners: how many}:
    regions covered by an odd number of the nine triangles, and by an even number.
    With places, points agreeing to that many decimals count as one (for irrational
    diagrams known only to more places than that)."""
    snap = (lambda p: p) if places is None else (lambda p: tuple(F(round(v * 10 ** places), 10 ** places) for v in p))
    flat = F(0) if places is None else F(1, 10 ** (places - 3))
    sides = [side for a, b, h in tri.values() for side in
             (((a, F(0)), (b, h)), ((a, F(0)), (b, -h)), ((b, -h), (b, h)))]
    sub = lambda p, q: (p[0] - q[0], p[1] - q[1])
    cross = lambda p, q: p[0] * q[1] - p[1] * q[0]
    points = [{snap(p) for p in side} for side in sides]
    for i, (p, q) in enumerate(sides):
        for j, (r, w) in enumerate(sides[:i]):
            d, e = sub(q, p), sub(w, r)
            det = cross(d, e)
            if det:
                u, v = cross(sub(r, p), e) / det, cross(sub(r, p), d) / det
                if -flat <= u <= 1 + flat and -flat <= v <= 1 + flat:
                    x = snap((p[0] + u * d[0], p[1] + u * d[1]))
                    points[i].add(x)
                    points[j].add(x)
    edges = set()
    for found in points:
        row = sorted(found)
        edges |= {e for a, b in zip(row, row[1:]) for e in ((a, b), (b, a))}

    def around(v):
        half = lambda d: 0 if d[1] > 0 or (d[1] == 0 and d[0] > 0) else 1

        def before(a, b):
            a, b = sub(a, v), sub(b, v)
            turn = cross(a, b)
            return half(a) - half(b) or (turn < 0) - (turn > 0)
        return sorted((b for a, b in edges if a == v), key=cmp_to_key(before))

    ring = {v: around(v) for v in {a for a, _ in edges}}
    left, count, bounded = set(edges), {0: Counter(), 1: Counter()}, 0
    while left:
        edge, walk = next(iter(left)), []
        while edge in left:
            left.remove(edge)
            walk.append(edge[0])
            a, b = edge
            edge = (b, ring[b][ring[b].index(a) - 1])
        if sum(cross(a, b) for a, b in zip(walk, walk[1:] + walk[:1])) < 0:
            continue  # the outside
        bounded += 1
        turns = [cross(sub(b, a), sub(c, b)) for a, b, c in zip(walk[-1:] + walk[:-1], walk, walk[1:] + walk[:1])]
        if min(turns) < -flat:
            raise ValueError("region is not convex")
        corners = [v for v, turn in zip(walk, turns) if turn > flat]
        x, y = (sum(c[k] for c in corners) / len(corners) for k in (0, 1))
        cover = sum(min(a, b) < x < max(a, b) and abs(y) < leg((a, b, h), x) for a, b, h in tri.values())
        count[cover % 2][len(corners)] += 1
    if len(ring) - len(edges) // 2 + bounded != 1:
        raise ValueError("Euler's formula fails")
    return dict(count[1]), dict(count[0])


def perspective(tri, k):
    """The map x/(1-x) -> k^2 x/(1-x).  It keeps lines, the axis, horizontal
    directions and the circle, so it turns one Sri Yantra into another."""
    down = lambda x: k * k * x / (1 - x + k * k * x)
    return {i: (down(a), down(b), k * h / (1 - b + k * k * b)) for i, (a, b, h) in tri.items()}


def whole_numbers(tri):
    """(diameter, triangles) scaled to integers."""
    d = lcm(*(v.denominator for t in tri.values() for v in t))
    return d, {i: tuple(int(v * d) for v in t) for i, t in tri.items()}


def rational_root(x):
    if x < 0:
        return None
    n, d = isqrt(x.numerator), isqrt(x.denominator)
    return F(n, d) if n * n == x.numerator and d * d == x.denominator else None


def closing_values(A, m, t):
    """Rational s that solve the equation: at most two, since it is quadratic in s."""
    f0, f1, f2 = (equation(A, m, t, F(k)) for k in (0, 1, -1))
    c, a = f0, (f1 + f2) / 2 - f0
    b = f1 - a - c
    root = rational_root(b * b - 4 * a * c)
    return [] if root is None or a == 0 else sorted({(-b + root) / (2 * a), (-b - root) / (2 * a)})


def run():
    examples, checks = {}, {}
    for name, (A, m, t, s, rho) in EXAMPLES.items():
        tri = build(A, m, t, s, rho)
        d, whole = whole_numbers(tri)
        moved = [perspective(tri, k) for k in (F(9, 10), F(21, 20), F(7, 6))]
        checks[name] = {
            "equation_is_zero": equation(A, m, t, s) == 0,
            "all_21_rules_hold": not broken_rules(tri),
            "well_formed": well_formed(tri),
            "exactly_43_small_triangles": small_regions(tri)[0] == {3: 43},
            "still_valid_after_perspective": all(not broken_rules(x) and well_formed(x) for x in moved),
        }
        examples[name] = {
            "parameters": dict(zip(("A", "m", "t", "s", "rho"), map(str, (A, m, t, s, rho)))),
            "circle_diameter": str(d),
            "triangles_apex_base_halfwidth": {str(i): [str(v) for v in w] for i, w in whole.items()},
        }
    tri = build(*EXAMPLES["matching_large_triangles"])
    checks["matching_large_triangles"]["triangles_3_and_7_congruent"] = (
        tri[3][2] == tri[7][2] and tri[3][0] - tri[3][1] == tri[7][1] - tri[7][0])
    return {
        "object_id": "LAB.SRIYANTRA.RATIONAL",
        "version": "0.1",
        "standing": "RESEARCH_SNAPSHOT_NOT_A_RECEIPT",
        "claim_type": "MATH",
        "rules": "Chiodo 2021, conditions (i)-(iii), doi:10.5802/crmath.163",
        "rule_count": len(INSCRIBED) + len(APEX_ON_BASE) + len(CONCURRENT),
        "examples": examples,
        "checks": checks,
        "status": "PASS" if all(v for c in checks.values() for v in c.values()) else "FAIL",
        "does_not_establish": [
            "a unique or canonical Sri Yantra",
            "Kulaichev's additional conditions, apart from congruent triangles 3 and 7 in one example",
            "how historical diagrams were drawn, or that any tradition used these numbers",
            "novelty; no earlier rational example was found in a brief search",
            "any theological or physical claim",
            "independent reproduction (R2)",
        ],
    }


def dumps(doc):
    return json.dumps(doc, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def svg():
    tri = build(*EXAMPLES["closest_to_traditional"])
    size, cx, top = 640, 380, 60
    px = lambda x, y: f"{cx + size * float(y):.2f} {top + size * float(x):.2f}"
    path = "".join(f"M{px(a, 0)}L{px(b, h)}L{px(b, -h)}Z" for a, b, h in tri.values())
    middle = float(tri[5][1] + tri[1][0]) / 2
    text = lambda y, s, n, c="#5b2a26": (
        f'<text x="{cx}" y="{y}" text-anchor="middle" font-size="{n}" fill="{c}">{s}</text>')
    return "\n".join((
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 780" width="760" height="780" '
        'font-family="Georgia, serif">',
        "<title>An exact Sri Yantra with rational coordinates</title>",
        '<rect width="100%" height="100%" fill="#fbf8f1"/>',
        text(34, "A Sri Yantra with whole-number coordinates", 20),
        f'<circle cx="{cx}" cy="{top + size // 2}" r="{size // 2}" fill="#fff6e3" stroke="#5b2a26" stroke-width="2"/>',
        f'<path d="{path}" fill="#b5452c" fill-opacity="0.85" fill-rule="evenodd"/>',
        f'<path d="{path}" fill="none" stroke="#5b2a26" stroke-width="1.3" stroke-linejoin="round"/>',
        f'<circle cx="{cx}" cy="{top + size * middle:.2f}" r="3" fill="#5b2a26"/>',
        text(732, "Nine triangles, all 21 contact rules satisfied exactly, 43 small triangles.", 14),
        text(756, "Float drawing of an exact construction. The central dot is decorative. Not evidence.", 11, "#8a8172"),
        "</svg>")) + "\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--write"]):
        print(__doc__)
        return 2
    doc = run()

    def save():
        RESULT.write_text(dumps(doc), encoding="utf-8")
        RENDER.write_text(svg(), encoding="utf-8")
    return gate.finish(dumps(doc), gate.not_pass(doc), save if argv else None)


if __name__ == "__main__":
    raise SystemExit(main())
