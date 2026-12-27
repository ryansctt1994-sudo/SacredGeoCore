"""Where could the squares, crosses and diamonds that people see come from?  Two ideas, tried on the model brain.

    python -m research.lab.squares            # recompute everything and print it (under a minute)
    python -m research.lab.squares --write    # rewrite the snapshot and the two pictures

1. Two spacings.  The sheet of vision.py likes one distance between dots.  Give it two favourite distances.
2. Four quarters.  Cut the sheet into the four quarters of the view, and let the quarters copy each other a little.
See docs/SQUARES.md.  This is a toy model in floating point, not a claim about real brains.
"""
from __future__ import annotations

import json
import sys
from cmath import exp as cexp, pi
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from math import acos, atan2, cos, degrees, exp, hypot, log, radians, sin, sqrt
from pathlib import Path
from random import Random

from research.lab import gate, sriyantra as sy, vision as v

RESEARCH = Path(__file__).resolve().parents[1]
RESULT = RESEARCH / "results" / "squares_v0.1.json"
RENDERS = {"two_spacings.svg": lambda: svg_spacings(), "four_quarters.svg": lambda: svg_quarters()}
PHI = (1 + sqrt(5)) / 2
N, SPREAD = 64, 0.08                                      # a square of N x N cells; how strict the spacings are
RATIOS = {"1": 1.0, "5/4": 1.25, "sqrt 2": sqrt(2), "golden": PHI, "sqrt 3": sqrt(3),
          "2 cos 22.5": 2 * cos(pi / 8), "2 cos 15": 2 * cos(pi / 12)}
DIALS = ((1.0, 1.1), (2.0, 1.1))                          # (bias, drive) of the two sheets grown together
GENTLE = ((2.0, 1.03), (2.0, 1.03))
FITTING = {"golden": (9.95, 8.45), "2 cos 22.5": (7.0, 7.0), "2 cos 15": (8.0, 8.0)}  # boxes with room for a star
FOLD = {"golden": 10, "2 cos 22.5": 8, "2 cos 15": 12}
STEPS, ROUNDS = 250, 300                                  # for the sheets, and for the quarters
HIGH, WIDE = 32, 16                                       # a quarter: half a turn of log-distance, a quarter turn
SHOWN = ((6, 1.0, 1.3, 2), (6, 1.0, 1.3, 1), (4, 1.0, 1.3, 1), (8, 1.0, 1.3, 1))      # waves, bias, drive, seed


# ------------------------------------------------------------ growing
def step(filt, u, one, two):
    """One step of vision.py's rule, u <- drive * coupling * response(u), for any sheet and coupling."""
    (b, d), (c, e) = one, two
    r, s, size = 1 / (1 + exp(b)), 1 / (1 + exp(c)), len(u) * len(u[0])
    g, h = d / (r * (1 - r)) / size, e / (s * (1 - s)) / size
    w = v.fft2([[complex(g * (1 / (1 + exp(b - z.real)) - r), h * (1 / (1 + exp(c - z.imag)) - s)) if z else 0j
                 for z in row] for row in u])
    w = [[(f * z).conjugate() for f, z in zip(fr, wr)] for fr, wr in zip(filt, w)]
    return [[z.conjugate() for z in row] for row in v.fft2(w)]


def lengths(box):
    """(length, direction) of the wave in every cell of the transform, in units of the first favourite."""
    turn = lambda k: k if k <= N // 2 else k - N
    return [[(hypot(x, y), atan2(y, x)) for x in (turn(i) / box[0] for i in range(N))]
            for y in (turn(j) / box[1] for j in range(N))]


@lru_cache(maxsize=None)
def cloth(ratio, seed, box=None, dials=DIALS):
    """(box, sheet, sheet): two sheets with two favourite wave lengths, 1 and ratio, in a box of lopsided size."""
    r = Random(seed)
    box = box or (r.uniform(9, 12), r.uniform(9, 12))
    near = lambda k, k0: exp(-((k - k0) / SPREAD) ** 2 / 2)
    filt = [[max(near(k, 1), near(k, ratio)) if k else 0 for k, _ in row] for row in lengths(box)]
    noise = [[[r.gauss(0, .1) for _ in range(N)] for _ in range(N)] for _ in dials]
    u = [[complex(*pair) for pair in zip(*rows)] for rows in zip(*noise)]
    for _ in range(STEPS):
        u = step(filt, u, *dials)
    return box, [[z.real for z in row] for row in u], [[z.imag for z in row] for row in u]


@lru_cache(maxsize=None)
def quarters(waves, bias, drive, seed, share):
    """The four quarters of the view.  Each has edges with nothing beyond, and its own noise.

    Rows go outwards, columns go from the horizontal to the vertical axis, in every quarter.  After each
    step a quarter keeps 1 - share of its own activity and takes share from the average of all four.
    """
    r, peak = Random(seed), sqrt(log(4) / 3 * 2)
    dog = lambda k: exp(-k * k / 2) - exp(-2 * k * k)
    far = lambda k: 2 * min(k, HIGH - k)
    filt = [[dog(peak * hypot(far(x), far(y)) / waves) / dog(peak) for x in range(2 * WIDE)] for y in range(HIGH)]
    q = [[[r.gauss(0, .1) for _ in range(WIDE)] for _ in range(HIGH)] for _ in range(4)]
    empty = [0j] * WIDE
    for _ in range(ROUNDS):
        pairs = [step(filt, [[complex(*z) for z in zip(*rows)] + empty for rows in zip(*q[k:k + 2])],
                      *((bias, drive),) * 2) for k in (0, 2)]
        q = [[[part(z) for z in row[:WIDE]] for row in p] for p in pairs
             for part in (lambda z: z.real, lambda z: z.imag)]
        if share:
            mean = [[share * sum(z) / 4 for z in zip(*rows)] for rows in zip(*q)]
            q = [[[(1 - share) * z + m for z, m in zip(row, mr)] for row, mr in zip(p, mean)] for p in q]
    return q


# ------------------------------------------------------------ measuring what grew
def rule(ratio):
    """Two waves of length 1 at angle a add up to one of length 2 cos(a/2).  The diamond's angle, in degrees."""
    a = degrees(2 * acos(ratio / 2))
    return min(a, 180 - a)


def harmonics(u, box):
    """For n = 2, 4 ... 12: how n-fold the directions of the waves near length 1 are.  1 is perfect."""
    t = v.fft2([[complex(z) for z in row] for row in u])
    ring = [(abs(z) ** 2, a) for row, where in zip(t, lengths(box)) for z, (k, a) in zip(row, where)
            if abs(k - 1) < .15]
    return [abs(sum(p * cexp(1j * n * a) for p, a in ring)) / sum(p for p, _ in ring) for n in range(2, 13, 2)]


def name(h):
    """'stripes', 'six-fold', 'mixed', or the angle of a diamond grid: two directions a apart give |cos(na/2)|."""
    if h[0] > .97:
        return "stripes"
    if max(h[0], h[1], 1 - h[2]) < .15:
        return "six-fold"
    miss = lambda a: max(abs(x - abs(cos(n * radians(a) / 2))) for x, n in zip(h[:5], (2, 4, 6, 8, 10)))
    best = min(range(20, 91), key=miss)
    return best if miss(best) < .12 else "mixed"


def starry(h, n):
    """Is it an n-fold star pattern, with no smaller symmetry standing out?"""
    return h[n // 2 - 1] > .8 and max(h[:n // 2 - 1]) < .35


def assemble(q):
    """The whole view, once round, from the four quarters: every second one is mirrored."""
    return [q[0][y] + q[1][y][::-1] + q[2][y] + q[3][y][::-1] for y in range(HIGH)]


def symmetry(q):
    """Common: the part shared by all four quarters (1/4 if they ignore each other, 1 if they are equal).
    Rings: the part that is plain rings.  Turned: how alike the rest is after a quarter turn (1: the same)."""
    square = lambda u: sum(z * z for row in u for z in row)
    mean = [[sum(z) / 4 for z in zip(*rows)] for rows in zip(*q)]
    u = assemble(q)
    rest = [[z - sum(row) / len(row) for z in row] for row in u]
    turned = sum(a * b for row in rest for a, b in zip(row, row[WIDE:] + row[:WIDE]))
    return {"common": round(4 * square(mean) / sum(map(square, q)), 2),
            "rings": round(1 - square(rest) / square(u), 2), "turned": round(turned / square(rest), 2)}


def _cloth(job):
    ratio, seed, box, dials = job
    box, *sheets = cloth(*job)
    return [harmonics(u, box) for u in sheets]


def _quarters(job):
    return symmetry(quarters(*job))


def run():
    seeds, settings = (1, 2, 3), [(w, b, 1.3, s) for w in (4, 6, 8, 10) for b in (.5, 1.0) for s in (1, 2)]
    with ProcessPoolExecutor() as pool:
        plain = pool.map(_cloth, [(r, s, None, DIALS) for r in RATIOS.values() for s in seeds])
        stars = pool.map(_cloth, [(RATIOS[k], s, box, GENTLE) for k, box in FITTING.items() for s in seeds[:2]])
        cut = pool.map(_quarters, [(*x, share) for share in (0, .05) for x in settings])
        plain, stars, cut = list(plain), list(stars), list(cut)
    grown = {k: [name(h) for two in plain[i * len(seeds):][:len(seeds)] for h in two] for i, k in enumerate(RATIOS)}
    return {
        "standing": "RESEARCH_SNAPSHOT_NOT_A_RECEIPT",
        "two_spacings": {"box": "9 to 12 waves each way, lopsided",
                         "rows": [{"ratio": k, "angle expected": round(rule(r), 1), "grown": grown[k]}
                                  for k, r in RATIOS.items()],
                         "stars in a box that fits": {
                             k: {"fold": FOLD[k], "stars": sum(starry(h, FOLD[k]) for two in stars[2 * i:][:2]
                                                               for h in two), "of": 4}
                             for i, k in enumerate(FITTING)}},
        "four_quarters": {"settings [waves round, bias, drive, seed]": [list(x) for x in settings],
                          "rows": [{"share": share, **{key: [m[key] for m in cut[i * len(settings):][:len(settings)]]
                                                       for key in ("common", "rings", "turned")}}
                                   for i, share in enumerate((0, .05))]},
        "does_not_establish": ["how real brains work", "that the quarters of a real brain copy each other this way",
                               "why anyone finds these figures sacred", "novelty"],
    }


# ------------------------------------------------------------ pictures
def region(u, place):
    """An SVG path around the parts of the sheet where u > 0, moved by place(x, y)."""
    tall, wide = len(u), len(u[0])
    at = lambda x, y: u[y][x] if 0 <= x < wide and 0 <= y < tall else -1
    follow, spot = {}, {}                                # each crossing of a cell's border leads to the next one
    for y in range(-1, tall):
        for x in range(-1, wide):
            corner = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
            value, crossings = [at(*c) for c in corner], []
            for k in range(4):
                p, q, a, b = corner[k], corner[k - 3], value[k], value[k - 3]
                if (a > 0) != (b > 0):
                    t, key = a / (a - b), (min(p, q), max(p, q))
                    spot[key] = [min(max(i + (j - i) * t, 0), most - 1) for i, j, most in zip(p, q, (wide, tall))]
                    crossings.append((a > 0, key))
            for k, (leaving, key) in enumerate(crossings):
                if leaving:
                    follow[key] = crossings[(k + 1) % len(crossings)][1]
    out = []
    while follow:
        key, loop = min(follow), []
        while key in follow:
            loop.append("%.1f %.1f" % place(*spot[key]))
            key = follow.pop(key)
        out.append("M" + "L".join(loop) + "Z")
    return "".join(out)


def page(wide, high, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wide} {high}" width="{wide}" height="{high}" '
            f'font-family="Georgia, serif" fill="#22333b">\n<title>{title}</title>\n'
            '<rect width="100%" height="100%" fill="#fbf8f1"/>\n' + "\n".join(body) + "\n</svg>\n")


def shown_cloths():
    return [(sqrt(2), 1, (8.0, 8.0), GENTLE), (PHI, 1, FITTING["golden"], (DIALS[0], GENTLE[0])),
            (RATIOS["2 cos 15"], 1, FITTING["2 cos 15"], GENTLE)]


def svg_spacings():
    with ProcessPoolExecutor() as pool:
        a, b, c = pool.map(cloth, *zip(*shown_cloths()))
    out = []
    for k, (u, title, ratio) in enumerate(((a[1], "squares", "√2"), (b[1], "golden diamonds", "φ = 1.618"),
                                           (b[2], "ten-fold stars", "φ = 1.618"), (c[1], "twelve-fold stars", "1.932"))):
        left = 20 + 230 * k
        path = region(u, lambda x, y: (left + x * 220 / (N - 1), 60 + y * 220 / (N - 1)))
        out.append(f'<rect x="{left}" y="60" width="220" height="220" fill="#22333b"/>'
                   f'<path d="{path}" fill="#f2c14e" fill-rule="evenodd"/>'
                   f'<text x="{left + 110}" y="28" text-anchor="middle" font-size="17">{title}</text>'
                   f'<text x="{left + 110}" y="48" text-anchor="middle" font-size="13">spacings {ratio} : 1</text>')
    place = lambda r, a: (110 + (r - 1) * 780, 590 - a * 2.6)
    curve = " ".join("%.1f,%.1f" % place(1 + k / 200, rule(1 + k / 200)) for k in range(200))
    out.append('<g stroke="#22333b" stroke-width="1"><path d="M110 590H900M110 590V340" fill="none"/></g>'
               f'<polyline points="{curve}" fill="none" stroke="#b5452c" stroke-width="2"/>')
    for a in (0, 30, 60, 90):
        out.append('<text x="100" y="%.1f" text-anchor="end" font-size="13">%d°</text>' % (place(1, a)[1] + 4, a))
    for r, text in ((1, "1"), (1.25, "5/4"), (sqrt(2), "√2"), (PHI, "φ"), (sqrt(3), "√3"), (RATIOS["2 cos 22.5"], "1.848"),
                    (RATIOS["2 cos 15"], "1.932")):
        out.append('<text x="%.1f" y="610" text-anchor="middle" font-size="13">%s</text>' % (place(r, 0)[0], text))
    snapshot = json.loads(RESULT.read_text(encoding="utf-8"))
    for row in snapshot["two_spacings"]["rows"]:
        for angle in sorted({a for a in row["grown"] if isinstance(a, int)}):
            out.append('<circle cx="%.1f" cy="%.1f" r="5" fill="#2f6f73" fill-opacity="0.75"/>'
                       % place(RATIOS[row["ratio"]], angle))
    out.append('<text x="110" y="322" font-size="15">Angle of the diamonds. Line: the rule. Dots: what grew from noise '
               'in lopsided boxes.</text><text x="505" y="634" text-anchor="middle" font-size="14">'
               'ratio of the two favourite spacings</text>')
    return page(950, 650, "What grows when the sheet likes two spacings", out)


def svg_quarters():
    jobs = [(*s, share) for share in (0, .05) for s in SHOWN]
    with ProcessPoolExecutor() as pool:
        views = [assemble(q) for q in pool.map(quarters, *zip(*jobs))]
    out = []
    for k, u in enumerate(views):
        cx, cy = 125 + 235 * (k % 4), 155 + 265 * (k // 4)

        def place(x, y):                                 # cells sit in the middle of their column
            size, turn = 110 * exp((y - 2 * HIGH + 1) * 2 * pi / 64), 2 * pi * (x + .5) / 64
            return cx + size * cos(turn), cy - size * sin(turn)
        # two rounds of the pattern outwards, each quarter drawn on its own so that the cuts stay cuts
        parts = []
        for part in range(4):
            strip = [row[WIDE * part:WIDE * (part + 1)] for row in u + u]
            strip = [[(3 * r[0] - r[1]) / 2] + r + [(3 * r[-1] - r[-2]) / 2] for r in strip]     # up to the cut
            edge = lambda x, part=part: WIDE * part + min(max(x - 1, -.5), WIDE - .5)
            parts.append(region(strip, lambda x, y: place(edge(x), y)))
        out.append(f'<circle cx="{cx}" cy="{cy}" r="110" fill="#22333b"/>'
                   f'<path d="{"".join(parts)}" fill="#f2c14e" fill-rule="evenodd"/>')
    out.append('<text x="478" y="28" text-anchor="middle" font-size="17">four quarters, each on its own</text>'
               '<text x="478" y="293" text-anchor="middle" font-size="17">the same four quarters, copying each other '
               'by one part in twenty</text>')
    return page(955, 545, "A view made of four quarters", out)


def problems(doc):
    """What docs/SQUARES.md says the model does, as conditions.  They concern the model, not real brains."""
    spacings, cut = doc["two_spacings"], {r["share"]: r for r in doc["four_quarters"]["rows"]}
    return gate.unmet({
        "every diamond grid has the angle of the rule": all(
            abs(g - rule(RATIOS[r["ratio"]])) < 6 for r in spacings["rows"] for g in r["grown"] if isinstance(g, int)),
        "the ratio sqrt 2 grew squares": any(isinstance(g, int) for r in spacings["rows"] if r["ratio"] == "sqrt 2"
                                            for g in r["grown"]),
        "ten- and twelve-fold stars grew, eight-fold did not":
            {k: s["stars"] for k, s in spacings["stars in a box that fits"].items()}
            == {"golden": 4, "2 cos 15": 4, "2 cos 22.5": 0},
        "separate quarters do not match": max(cut[0]["common"]) < .6 and max(cut[0]["turned"]) < .2,
        "quarters that copy each other become equal": min(cut[.05]["common"]) == 1})


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--write"]):
        print(__doc__)
        return 2
    doc = run()
    text = sy.dumps(doc)

    def save():
        RESULT.write_text(text, encoding="utf-8")
        for file, draw in RENDERS.items():
            (RESEARCH / "renders" / file).write_text(draw(), encoding="utf-8")
    return gate.finish(text, problems(doc), save if argv else None)


if __name__ == "__main__":
    raise SystemExit(main())
