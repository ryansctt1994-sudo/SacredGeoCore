"""Four guesses about sacred geometry, written down first and then tested.

    python -m research.lab.explorations            # recompute and print the result
    python -m research.lab.explorations --write    # rewrite the snapshot and SVGs

1. an exactly golden Sri Yantra         2. whether the Flower of Life favours the golden ratio
3. how cheap near-misses are            4. how much of the Flower and the Sri Yantra is forced

Guesses 1, 2 and 4 use exact arithmetic; guess 3 is a seeded random sample in floats.
See docs/EXPLORATIONS.md.
"""
from __future__ import annotations

import random
import sys
from bisect import bisect_left
from fractions import Fraction as F
from functools import total_ordering
from itertools import combinations
from math import e, gcd, pi, sqrt
from pathlib import Path

from research.lab import gate, sriyantra as sy

RESEARCH = Path(__file__).resolve().parents[1]
RESULT = RESEARCH / "results" / "explorations_v0.1.json"
GOLDEN_RENDER = RESEARCH / "renders" / "golden_sriyantra.svg"
FLOWER_RENDER = RESEARCH / "renders" / "bending_flower.svg"
PRIME = (1 << 61) - 1


# ------------------------------------------------------------ 1. golden Sri Yantra
@total_ordering
class Golden:
    """a + b*sqrt(5) with rational a, b."""
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a, self.b = F(a), F(b)

    @staticmethod
    def of(x):
        return x if isinstance(x, Golden) else Golden(x)

    def __add__(self, o):
        o = Golden.of(o)
        return Golden(self.a + o.a, self.b + o.b)

    def __neg__(self):
        return Golden(-self.a, -self.b)

    def __sub__(self, o):
        return self + -Golden.of(o)

    def __rsub__(self, o):
        return Golden.of(o) - self

    def __mul__(self, o):
        o = Golden.of(o)
        return Golden(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    def __truediv__(self, o):
        o = Golden.of(o)
        n = o.a ** 2 - 5 * o.b ** 2
        return self * Golden(o.a / n, -o.b / n)

    def __rtruediv__(self, o):
        return Golden.of(o) / self

    def __pow__(self, n):
        out = Golden(1)
        for _ in range(n):
            out = out * self
        return out

    __radd__, __rmul__ = __add__, __mul__

    def __bool__(self):
        return bool(self.a or self.b)

    def positive(self):
        a, b = self.a, self.b
        if a >= 0 and b >= 0:
            return bool(self)
        if a <= 0 and b <= 0:
            return False
        return (a * a > 5 * b * b) == (a > 0)

    def __eq__(self, o):
        o = Golden.of(o)
        return self.a == o.a and self.b == o.b

    def __lt__(self, o):
        return (Golden.of(o) - self).positive()

    def __abs__(self):
        return self if self.positive() else -self

    def __hash__(self):
        return hash((self.a, self.b)) if self.b else hash(self.a)

    def __float__(self):
        return float(self.a) + float(self.b) * sqrt(5)

    def __str__(self):
        return f"{self.a} + {self.b}*sqrt5"


PHI = Golden(F(1, 2), F(1, 2))
# found by a search that is not part of this file; A = 1/phi is forced by the two golden triangles
GOLDEN = (1 / PHI, (PHI + 7) / 22, 16 * PHI - 24, Golden(F(-24973, 661), F(11207, 661)))


def golden_diagram():
    """Depths in Q(sqrt5), and the squares of the half widths, for rho^2 = phi."""
    flat = sy.build(*GOLDEN, Golden(1))
    down = lambda x: PHI * x / (1 - x + PHI * x)
    return flat, {i: (down(a), down(b), PHI * h * h / (1 - b + PHI * b) ** 2) for i, (a, b, h) in flat.items()}


def golden_result():
    flat, tri = golden_diagram()
    slope2 = lambda i: (tri[i][0] - tri[i][1]) ** 2 / tri[i][2]
    checks = {
        "all_21_rules_hold": sy.equation(*GOLDEN) == 0 and not sy.broken_rules(flat),
        "well_formed": sy.well_formed(flat),
        "exactly_43_small_triangles": sy.small_regions(flat)[0] == {3: 43},
        "large_triangles_on_the_circle": all(tri[i][2] == tri[i][1] * (1 - tri[i][1]) for i in (3, 7)),
        "large_triangles_have_the_golden_slope": slope2(3) == PHI and slope2(7) == PHI,
        "bases_3_and_7_cut_the_diameter_in_the_golden_ratio": tri[7][1] == 1 / PHI and tri[3][1] == 1 - 1 / PHI,
    }
    return {"base_depths": {str(i): str(t[1]) for i, t in tri.items()}, "checks": checks}


# ------------------------------------------------------------ the Flower, in lattice coordinates
# (x, y) means x + y*w with w a sixth root of unity; its squared length is x^2 + xy + y^2.
AROUND = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1))


def norm(x, y):
    return x * x + x * y + y * y


def flower(rings):
    """Centres of the flower with this many rings: 7, 19, 37, ... circles of radius 1."""
    span = range(-rings, rings + 1)
    return [(x, y) for x in span for y in span if abs(x + y) <= rings]


def squarefree(n):
    d, out = 2, 1
    while d * d <= n:
        odd = 0
        while n % d == 0:
            n, odd = n // d, odd ^ 1
        out *= d if odd else 1
        d += 1
    return out * n


# ------------------------------------------------------------ 2. does the Flower favour sqrt5?
def first_layer_roots():
    """Join every two of the 37 lattice points of the flower by a line; which square roots
    are needed to say where the lines cross the 19 circles?"""
    points, found = flower(3), set()
    for (x, y), (u, v) in combinations(points, 2):
        n = norm(u - x, v - y)
        for a, b in flower(2):
            k = (u - x) * (b - y) - (v - y) * (a - x)   # distance to the line is k*sqrt(3)/2/sqrt(n)
            d = 4 * n - 3 * k * k
            if d > 0:
                found.add(squarefree(d))
    return sorted(found)


def shortest_direction_with_root(root, limit=400):
    """Least squared length of a primitive lattice step whose lines need this square root."""
    span = range(0, 21)
    norms = sorted({norm(x, y) for x in span for y in span if gcd(x, y) == 1})
    for n in norms:
        if n <= limit and any(squarefree(4 * n - 3 * k * k) == root for k in range(2 * n) if 4 * n > 3 * k * k):
            return n
    return None


# ------------------------------------------------------------ 3. near-misses
FAMOUS = {"phi": (1 + sqrt(5)) / 2, "sqrt2": sqrt(2), "sqrt3": sqrt(3), "sqrt5": sqrt(5), "pi": pi,
          "half_pi": pi / 2, "e": e, "phi_squared": (3 + sqrt(5)) / 2, "sqrt_phi": sqrt((1 + sqrt(5)) / 2)}
DULL = [1.50371 + 0.01 * k for k in range(25)]


def random_yantra(rng):
    while True:
        A, m, t, rho = rng.uniform(.35, .8), rng.uniform(.1, .8), rng.uniform(.5, 3), rng.uniform(1, 1.9)
        c, f1, f2 = (sy.equation(A, m, t, s) for s in (0, 1, -1))
        a = (f1 + f2) / 2 - c
        b = f1 - a - c
        d = b * b - 4 * a * c
        if a == 0 or d < 0:
            continue
        for s in ((-b + sqrt(d)) / (2 * a), (-b - sqrt(d)) / (2 * a)):
            try:
                tri = sy.build(A, m, t, s, rho)
            except ZeroDivisionError:
                continue
            bases = [0] + [tri[i][1] for i in range(1, 10)] + [1]
            if (all(x < y for x, y in zip(bases, bases[1:]))
                    and all(h > 0 and h * h <= b * (1 - b) + 1e-9 for _, b, h in tri.values())
                    and all(0 < sy.leg(tri[i], tri[j][1]) <= tri[j][2] + 1e-9 for i, j, _ in sy.CONCURRENT)):
                return tri


def near_misses(count=600, seed=1):
    """How often some ratio of two lengths in a random Sri Yantra is within 0.1% of a number."""
    rng, tables = random.Random(seed), []
    for _ in range(count):
        tri = random_yantra(rng)
        lengths = [v for a, b, h in tri.values() for v in (b, 1 - b, 2 * h, abs(a - b))] + [1.0]
        tables.append(sorted(max(x, y) / min(x, y) for x, y in combinations(lengths, 2)))

    def close(table, x):
        i = bisect_left(table, x * .999)
        return i < len(table) and table[i] <= x * 1.001
    share = lambda x: round(sum(close(t, x) for t in tables) / count, 2)
    dull = sorted(map(share, DULL))
    return {
        "random_yantras": count,
        "share_with_a_ratio_within_0.1_percent": {k: share(x) for k, x in FAMOUS.items()},
        "same_for_25_dull_numbers_from_1.50_to_1.75": {"least": dull[0], "median": dull[12], "most": dull[-1]},
        "share_close_to_at_least_one_famous_number": round(
            sum(any(close(t, x) for x in FAMOUS.values()) for t in tables) / count, 3),
    }


# ------------------------------------------------------------ 4. what is forced
def rank(rows):
    """Rank modulo a prime, hence never more than the true rank."""
    pivots = {}
    for row in rows:
        row = {k: v % PRIME for k, v in row.items() if v % PRIME}
        while row:
            k = min(row)
            if k not in pivots:
                inverse = pow(row[k], -1, PRIME)
                pivots[k] = {j: v * inverse % PRIME for j, v in row.items()}
                break
            c = row[k]
            for j, v in pivots[k].items():
                new = (row.get(j, 0) - c * v) % PRIME
                if new:
                    row[j] = new
                else:
                    row.pop(j, None)
    return len(pivots)


def flower_count(rings):
    """Let every circle and every point where three or more of them meet move freely.
    How many ways are there to move them (to first order) without undoing a meeting?"""
    circles = flower(rings)
    on = {}
    for i, (x, y) in enumerate(circles):
        for a, b in AROUND:
            on.setdefault((x + a, y + b), []).append(i)
    on = {p: v for p, v in on.items() if len(v) >= 3}
    rows = []
    for j, ((x, y), members) in enumerate(on.items()):
        at = 3 * len(circles) + 2 * j
        for i in members:       # x^2+xy+y^2 - a x - b y - c = 0, differentiated
            u, v = circles[i]
            rows.append({3 * i: -x, 3 * i + 1: -y, 3 * i + 2: -1,
                         at: 2 * (x - u) + (y - v), at + 1: (x - u) + 2 * (y - v)})
    unknowns = 3 * len(circles) + 2 * len(on)
    independent = rank(rows)
    return {"circles": len(circles), "meetings": len(rows), "ways_to_move": unknowns - independent,
            "coincidences_that_come_free": len(rows) - independent}


def _times(p, q):
    """(x + y w)(u + v w) with w^2 = w - 1."""
    (x, y), (u, v) = p, q
    return x * u - y * v, x * v + y * u + y * v


def _bar(p):
    return p[0] + p[1], -p[1]


def motions():
    """Twelve ways to move the points of the endless Flower, as functions of the lattice point."""
    one, w = (1, 0), (0, 1)
    i3 = (-1, 2)                                         # i*sqrt3 = 2w - 1
    plus = lambda p, q: (p[0] + q[0], p[1] + q[1])
    scale = lambda n, p: (n * p[0], n * p[1])

    def power(z, n):
        out = one
        for _ in range(n):
            out = _times(out, z)
        return out
    out = {}
    for n in range(3):
        for name, c in (("1", one), ("i", i3)):
            out[f"mobius {name}*z^{n}"] = lambda z, n=n, c=c: _times(c, power(z, n))
    # rows of points along the unit step d slide sideways, alternate rows in opposite directions
    out["alternate rows, direction 1"] = lambda z: scale(-1 if z[1] % 2 else 1, i3)
    out["alternate rows, direction w"] = lambda z: scale(-1 if z[0] % 2 else 1, _times(i3, w))
    out["alternate rows, direction w^2"] = lambda z: scale(-1 if (z[0] + z[1]) % 2 else 1, _times(i3, _times(w, w)))
    out["z^3 - conj(z)"] = lambda z: plus(power(z, 3), scale(-1, _bar(z)))
    out["i(z^3 + conj(z))"] = lambda z: _times(i3, plus(power(z, 3), _bar(z)))
    out["i(z^4 + 2 conj(z)^2)"] = lambda z: _times(i3, plus(power(z, 4), scale(2, power(_bar(z), 2))))
    return out


def keeps_circles(move, z):
    """To first order, do the six neighbours of z stay on one circle?  Their outward speeds,
    in order round the circle, must have no second or third harmonic."""
    out = []
    for d in AROUND:
        p = _times(_bar(d), move((z[0] + d[0], z[1] + d[1])))
        out.append(2 * p[0] + p[1])                      # twice the real part
    second = [out[k] + out[k + 3] for k in range(3)]
    return second[0] == second[1] == second[2] and sum((-1) ** k * v for k, v in enumerate(out)) == 0


def motions_result():
    """Every motion is a polynomial of degree at most 4 or repeats after two steps, so a 7 by 7
    box settles the endless Flower.  Independence is tested on the 19 points of two rings."""
    moves = list(motions().values())
    box = [(x, y) for x in range(-3, 4) for y in range(-3, 4)]
    rows = [{k: v for k, v in enumerate(c for z in flower(2) for c in move(z))} for move in moves]
    return all(keeps_circles(m, z) for m in moves for z in box), rank(rows)


def bent_flower(k):
    """An exact finite bend.  k^2 = 3 is the perfect Flower.  Returns (point, centre, radius^2)
    where point(a, b) and centre(a, b) are (across the rows, along the row)."""
    h, u = (k + 3 / k) / 4, (k - 3 / k) / 8
    side = lambda a: -1 if a % 2 else 1
    return (lambda a, b: (a * h + side(a) * u, b + F(a, 2)),
            lambda a, b: (a * h - side(a) * u, b + F(a, 2)), 1 + 4 * u * u)


def bend_is_exact(k):
    point, centre, r2 = bent_flower(F(k))
    return all((point(a + x, b + y)[0] - centre(a, b)[0]) ** 2 + (point(a + x, b + y)[1] - centre(a, b)[1]) ** 2 == r2
               for a in (0, 1) for b in (0, 1) for x, y in AROUND)


class _Dual:
    """value + slope*eps, for exact derivatives."""

    def __init__(self, v, d=0):
        self.v, self.d = F(v), F(d)

    @staticmethod
    def of(x):
        return x if isinstance(x, _Dual) else _Dual(x)

    def __add__(self, o):
        o = _Dual.of(o)
        return _Dual(self.v + o.v, self.d + o.d)

    def __mul__(self, o):
        o = _Dual.of(o)
        return _Dual(self.v * o.v, self.v * o.d + self.d * o.v)

    def __sub__(self, o):
        return self + _Dual.of(o) * -1

    def __truediv__(self, o):
        return _Dual(self.v / o.v, (self.d * o.v - self.v * o.d) / o.v ** 2)

    __radd__, __rmul__ = __add__, __mul__


def yantra_count(example):
    """The same count for the Sri Yantra: 27 numbers, 23 conditions."""
    tri = sy.build(*sy.EXAMPLES[example])
    numbers = [v for i in range(1, 10) for v in tri[i]]
    columns = []
    for n in range(27):
        v = [_Dual(x, k == n) for k, x in enumerate(numbers)]
        t = {i + 1: v[3 * i:3 * i + 3] for i in range(9)}
        out = [x for i in sy.INSCRIBED for x in (t[i][2] * t[i][2] - t[i][1] * (1 + t[i][1] * -1), t[i][0])]
        out += [t[i][0] - t[j][1] for i, j in sy.APEX_ON_BASE]
        out += [sy.leg(t[i], t[j][1]) - sy.leg(t[k], t[j][1]) for i, j, k in sy.CONCURRENT]
        columns.append([_Dual.of(x).d for x in out])
    mod = lambda x: x.numerator * pow(x.denominator, -1, PRIME)
    rows = [{n: mod(columns[n][i]) for n in range(27)} for i in range(len(columns[0]))]
    independent = rank(rows)
    return {"conditions": len(rows), "ways_to_move": 27 - independent,
            "coincidences_that_come_free": len(rows) - independent}


# ------------------------------------------------------------ results
def run():
    golden = golden_result()
    roots = first_layer_roots()
    counts = {str(n): flower_count(n) for n in range(1, 9)}
    hexagon = lambda n: 3 * n * (n + 1) + 1
    exact, independent = motions_result()
    yantras = {name: yantra_count(name) for name in sy.EXAMPLES}
    checks = dict(golden["checks"])
    checks.update({
        "sqrt5_absent_from_the_first_layer": 5 not in roots,
        "twelve_motions_keep_every_circle": exact and independent == 12,
        "no_other_motions": all(counts[str(n)]["ways_to_move"] == 12 for n in range(2, 9)),
        "free_coincidences_are_hexagon_numbers": all(
            counts[str(n)]["coincidences_that_come_free"] == hexagon(n - 2) for n in range(2, 9)),
        "bent_flowers_are_exact": all(bend_is_exact(k) for k in (F(7, 4), 2, 3)),
        "grid_flower_has_radius_phi_minus_half": bent_flower(F(3))[2] == (PHI - F(1, 2)) ** 2,
        "sri_yantra_has_no_free_coincidences": all(
            y["coincidences_that_come_free"] == 0 and y["ways_to_move"] == 4 for y in yantras.values()),
    })
    return {
        "object_id": "LAB.EXPLORATIONS",
        "version": "0.1",
        "standing": "RESEARCH_SNAPSHOT_NOT_A_RECEIPT",
        "claim_type": "MATH",
        "golden_sri_yantra": {"parameters_A_m_t_s": list(map(str, GOLDEN)), "rho_squared": str(PHI),
                              "base_depths": golden["base_depths"]},
        "flower_first_layer": {"square_roots_needed": roots,
                               "shortest_squared_step_needing_sqrt5": shortest_direction_with_root(5)},
        "near_misses": near_misses(),
        "flower_by_rings": counts,
        "flower_motions": list(motions()),
        "sri_yantra": yantras,
        "checks": checks,
        "status": "PASS" if all(checks.values()) else "FAIL",
        "does_not_establish": [
            "that any tradition used or intended these numbers",
            "novelty",
            "that every first-order motion of the Flower extends to a finite one; only one family is given exactly",
            "anything about near-misses beyond this sampling scheme",
            "any theological or physical claim",
            "independent reproduction (R2)",
        ],
    }


def golden_svg():
    tri = {i: (float(a), float(b), sqrt(float(h2))) for i, (a, b, h2) in golden_diagram()[1].items()}
    size, cx, top = 640, 380, 60
    path = "".join(f"M{cx} {top + size * a:.2f}L{cx + size * h:.2f} {top + size * b:.2f}"
                   f"L{cx - size * h:.2f} {top + size * b:.2f}Z" for a, b, h in tri.values())
    text = lambda y, s, n, c="#5a3d0c": (
        f'<text x="{cx}" y="{y}" text-anchor="middle" font-size="{n}" fill="{c}">{s}</text>')
    return "\n".join((
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 780" width="760" height="780" '
        'font-family="Georgia, serif">',
        "<title>A Sri Yantra built from the golden ratio</title>",
        '<rect width="100%" height="100%" fill="#fbf8f1"/>',
        text(34, "A golden Sri Yantra", 20),
        f'<circle cx="{cx}" cy="{top + size // 2}" r="{size // 2}" fill="#fff6e3" stroke="#5a3d0c" stroke-width="2"/>',
        f'<path d="{path}" fill="#c98a1b" fill-rule="evenodd" stroke="#5a3d0c" stroke-width="1.3" stroke-linejoin="round"/>',
        text(732, "Every depth has the form a + b√5. The two large triangles have slope √φ exactly.", 14),
        text(756, "Float drawing of an exact construction. Not evidence.", 11, "#8a8172"),
        "</svg>")) + "\n"


def flower_svg():
    unit, parts = 52, []
    panels = ((sqrt(3), "The perfect Flower", "spacing √3/2, radius 1"),
              (2.0, "Bent a little", "spacing 7/8, radius √65/8"),
              (3.0, "Bent onto a square grid", "spacing 1, radius √5/2 = φ − ½"))
    for n, (k, title, note) in enumerate(panels):
        h, u = (k + 3 / k) / 4, (k - 3 / k) / 8
        cx, cy, r = 190 + 370 * n, 230, sqrt(1 + 4 * u * u)
        side = lambda a: -1 if a % 2 else 1
        at = lambda a, b, s: (cx + unit * (b + a / 2), cy + unit * (a * h + s * side(a) * u))
        for a, b in flower(2):
            x, y = at(a, b, -1)
            parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{unit * r:.2f}" fill="none" stroke="#2f4858" stroke-width="1.4"/>')
        for a, b in flower(2):
            x, y = at(a, b, 1)
            parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3.4" fill="#d99a2b"/>')
        for y, s, z in ((36, title, 19), (426, note, 14)):
            parts.append(f'<text x="{cx}" y="{y}" text-anchor="middle" font-size="{z}" fill="#2f4858">{s}</text>')
    return "\n".join((
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 480" width="1120" height="480" '
        'font-family="Georgia, serif">',
        "<title>The Flower of Life bends without losing a meeting point</title>",
        '<rect width="100%" height="100%" fill="#fbf8f1"/>', *parts,
        '<text x="560" y="462" text-anchor="middle" font-size="12" fill="#8a8172">'
        "19 equal circles each time. Every circle still passes through its dots exactly. Float drawing, not evidence.</text>",
        "</svg>")) + "\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--write"]):
        print(__doc__)
        return 2
    doc = run()

    def save():
        RESULT.write_text(sy.dumps(doc), encoding="utf-8")
        GOLDEN_RENDER.write_text(golden_svg(), encoding="utf-8")
        FLOWER_RENDER.write_text(flower_svg(), encoding="utf-8")
    return gate.finish(sy.dumps(doc), gate.not_pass(doc), save if argv else None)


if __name__ == "__main__":
    raise SystemExit(main())
