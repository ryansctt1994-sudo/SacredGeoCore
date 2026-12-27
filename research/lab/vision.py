"""What does a simple model brain draw when it sees nothing, and is it the Flower of Life?

    python -m research.lab.vision            # recompute everything and print it (about half a minute)
    python -m research.lab.vision --write    # rewrite the snapshot and the two pictures

A sheet of model brain cells excites near neighbours and calms far ones, and starts from noise.
The sheet is then seen through the eye-to-brain map, which is close to a complex logarithm.
See docs/VISION.md.  This is a toy model in floating point, not a claim about real brains.
"""
from __future__ import annotations

import sys
from cmath import exp as cexp, pi
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from math import acosh, atan2, cos, cosh, exp, hypot, log, sin, sqrt
from pathlib import Path
from random import Random

from research.lab import gate, sriyantra as sy

RESEARCH = Path(__file__).resolve().parents[1]
RESULT = RESEARCH / "results" / "vision_v0.1.json"
RENDERS = {"vision.svg": lambda: svg_vision(), "swelling_flower.svg": lambda: svg_flowers()}
W, H, WAVES = 64, 32, 10          # the sheet: once round the visual field, and half as far outwards
STEPS = 400
BIASES, DRIVES, SEEDS = (0.0, 0.1, 0.2, 0.5, 1.0, 2.0), (1.1, 2.0), (1, 2, 3, 4)
SHOWN = ((0.5, 1.1, 4), (0.0, 1.1, 3), (-0.5, 1.1, 1), (0.0, 1.1, 1))


# ------------------------------------------------------------ the sheet of cells
TWIDDLE = {n: [cexp(-2j * pi * k / n) for k in range(n // 2)] for n in (8, 16, 32, 64)}


def fft(a):
    n = len(a)
    if n == 4:
        p, q, r, s = a[0] + a[2], a[0] - a[2], a[1] + a[3], (a[1] - a[3]) * -1j
        return [p + r, q + s, p - r, q - s]
    even, odd = fft(a[::2]), fft(a[1::2])
    odd = [w * x for w, x in zip(TWIDDLE[n], odd)]
    return [x + y for x, y in zip(even, odd)] + [x - y for x, y in zip(even, odd)]


def fft2(rows):
    return [list(c) for c in zip(*(fft(list(c)) for c in zip(*(fft(r) for r in rows))))]


def coupling():
    """Near excitation minus far calming, as a filter: strongest (1) at WAVES waves per turn, 0 at 0."""
    peak = sqrt(log(4) / 3 * 2)                          # where exp(-k^2/2) - exp(-2k^2) is largest
    dog = lambda k: exp(-k * k / 2) - exp(-2 * k * k)
    far = lambda k, n: min(k, n - k)
    return [[dog(peak * hypot(far(x, W), 2 * far(y, H)) / WAVES) / dog(peak) for x in range(W)]
            for y in range(H)]


@lru_cache(maxsize=None)
def grow(one, two):
    """Two independent sheets at once (real and imaginary part).  Each is (bias, drive, seed).

    Every step replaces activity u by drive * coupling * response(u).  The response is an S-curve
    with slope 1 at rest; bias says how unequally it treats more and less activity (0: equally).
    """
    filt, noise = coupling(), [Random(s[2]) for s in (one, two)]
    u = [[complex(noise[0].gauss(0, .1), noise[1].gauss(0, .1)) for _ in range(W)] for _ in range(H)]
    rest = [1 / (1 + exp(s[0])) for s in (one, two)]
    gain = [s[1] / (r * (1 - r)) / (W * H) for s, r in zip((one, two), rest)]
    (b, c), (r, s), (g, h) = (one[0], two[0]), rest, gain
    for _ in range(STEPS):
        v = fft2([[complex(g * (1 / (1 + exp(b - z.real)) - r), h * (1 / (1 + exp(c - z.imag)) - s))
                   for z in row] for row in u])
        v = [[(f * z).conjugate() for f, z in zip(fr, vr)] for fr, vr in zip(filt, v)]
        u = [[z.conjugate() for z in row] for row in fft2(v)]
    return [[z.real for z in row] for row in u], [[z.imag for z in row] for row in u]


# ------------------------------------------------------------ measuring what grew
def tops(u):
    """Positions of the local maxima, refined between cells."""
    out = []
    for y in range(H):
        for x in range(W):
            at = lambda dx, dy: u[(y + dy) % H][(x + dx) % W]
            c = u[y][x]
            if c > 0 and all(c > at(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j):
                shift = [(a - b) / (2 * (a - 2 * c + b)) for a, b in ((at(-1, 0), at(1, 0)), (at(0, -1), at(0, 1)))]
                out.append((x + shift[0], y + shift[1]))
    return out


def fold(points, n):
    """How n-fold the nearest n neighbours of a point are, on average: 1 is perfect."""
    total = 0
    for x, y in points:
        near = sorted((hypot(a, b), atan2(b, a)) for p, q in points if (p, q) != (x, y)
                      for a, b in [((p - x + W / 2) % W - W / 2, (q - y + H / 2) % H - H / 2)])[:n]
        total += abs(sum(cexp(1j * n * t) for _, t in near)) / n
    return total / len(points)


def islands(u):
    """How many separate regions are above half of the highest activity: many for dots, few for stripes."""
    level = max(map(max, u)) / 2
    todo, count = {(x, y) for y in range(H) for x in range(W) if u[y][x] > level}, 0
    while todo:
        count, edge = count + 1, [todo.pop()]
        while edge:
            x, y = edge.pop()
            for near in (((x + 1) % W, y), ((x - 1) % W, y), (x, (y + 1) % H), (x, (y - 1) % H)):
                if near in todo:
                    todo.remove(near)
                    edge.append(near)
    return count


def measure(u):
    dots = tops(u)
    return {"islands": islands(u), "sixness": round(fold(dots, 6), 2), "fourness": round(fold(dots, 4), 2)}


def _pair(settings):
    return [measure(u) for u in grow(*settings)]


def scan():
    todo = [(b, d, s) for d in DRIVES for b in BIASES for s in SEEDS]
    pairs = list(zip(todo[::2], todo[1::2]))
    with ProcessPoolExecutor() as pool:
        found = [m for pair in pool.map(_pair, pairs) for m in pair]
    rows = []
    for k in range(0, len(todo), len(SEEDS)):
        part = found[k:k + len(SEEDS)]
        rows.append({"drive": todo[k][1], "bias": todo[k][0],
                     **{key: [m[key] for m in part] for key in ("islands", "sixness", "fourness")}})
    return rows


def by_chance(trials=20, dots=43):
    """The same two measures for dots thrown at random."""
    r = Random(0)
    sets = [[(r.uniform(0, W), r.uniform(0, H)) for _ in range(dots)] for _ in range(trials)]
    return {f"{n}": round(sum(fold(p, n) for p in sets) / trials, 2) for n in (6, 4)}


# ------------------------------------------------------------ the swelling Flower
def swell(p, q):
    """(log A, log B) for the Flower with points A^m B^n in which p steps of A and q of B make one turn.

    The circle belonging to a point passes through its six neighbours.  That happens exactly when
    cosh(Re) / cos(Im) is the same for log A, log B and log B - log A.
    """
    w = cexp(1j * pi / 3)
    a = 2j * pi / (p + q * w)
    if q == 0:                                           # rings: a formula
        turn = 2 * pi / p
        return 1j * turn, complex(-acosh(cos(turn / 2) / cos(turn)), turn / 2)
    level = lambda z: cosh(z.real) / cos(z.imag)

    def miss(a):
        b = (2j * pi - p * a) / q
        return complex(level(a) - level(b), level(a) - level(b - a))
    for _ in range(60):                                  # Newton's method, two real unknowns
        f, h = miss(a), 1e-6
        dx, dy = (miss(a + h) - f) / h, (miss(a + 1j * h) - f) / h
        det = dx.real * dy.imag - dx.imag * dy.real
        a -= complex(f.real * dy.imag - f.imag * dy.real, dx.real * f.imag - dx.imag * f.real) / det
    return a, (2j * pi - p * a) / q


def neighbours(a, b):
    return [cexp(z) for z in (a, b, b - a, -a, -b, a - b)]


def circle_of(a, b):
    """(centre, radius) of the circle belonging to the point 1: centre c, radius sqrt(c^2 - 1)."""
    c = cosh(a.real) / cos(a.imag)
    return c, sqrt(c * c - 1)


def error(a, b):
    c, r = circle_of(a, b)
    return max(abs(abs(z - c) - r) for z in neighbours(a, b))


def as_motion(e=1e-3):
    """Compare a barely swollen Flower with the motion z^3 - conj(z) found in explorations.py.

    Undo turning, scaling and the ordinary circle-preserving part with 2 tanh(log / 2); what is left,
    divided by the square of the size, should be a multiple of z^3 - conj(z), plus a multiple of z.
    """
    rise = acosh(cos(e / 2) / cos(e)) / (sqrt(3) / 2)
    worst = 0
    for m in range(-2, 3):
        for n in range(-2, 3):
            z = m + n * cexp(1j * pi / 3)
            t = complex(rise * z.imag, e * z.real) / 2    # half the logarithm of the point
            t = (t + t ** 3 * (-1 / 3 + 2 * t * t / 15)) * 2 / (1j * e)       # tanh, tiny argument
            left = (t.conjugate() - z) / e ** 2            # the picture is mirrored, so conjugate
            worst = max(worst, abs(left - ((z ** 3 - z.conjugate()) / 12 + z / 12)))
    return worst


def run():
    rings = []
    for n in (5, 6, 8, 12, 16, 24, 48):
        a, b = swell(n, 0)
        rings.append({"petals": n, "growth per ring": round(exp(-b.real), 5),
                      "same with perfect triangles in the brain": round(exp(sqrt(3) * pi / n), 5)})
    return {
        "standing": "RESEARCH_SNAPSHOT_NOT_A_RECEIPT",
        "simulation": {"sheet": [W, H], "waves around": WAVES, "steps": STEPS, "seeds": list(SEEDS),
                       "random dots": {"sixness": by_chance()["6"], "fourness": by_chance()["4"]},
                       "rows": scan()},
        "swelling_flower": {"rings": rings,
                            "spirals": [{"spirals": [p, q, p + q],
                                         "worst error": "below 1e-9" if error(*swell(p, q)) < 1e-9 else "FAILED"}
                                        for p, q in ((3, 5), (5, 8), (8, 13))]},
        "mismatch with the motion z^3 - conj(z)": {str(e): float("%.2g" % as_motion(e)) for e in (.1, .01)},
        "does_not_establish": ["how real brains work", "why anyone finds these figures sacred",
                               "that ancient artists drew visions", "novelty"],
    }


# ------------------------------------------------------------ pictures
def region(u, place, curved):
    """An SVG path for the part of the sheet where u > 0, moved by place(x, y)."""
    out = []
    add = lambda shape: out.append("M" + "L".join("%.1f %.1f" % place(*p) for p in shape) + "Z")
    for y in range(H - 1):
        start = None                                     # a run of cells that are entirely inside
        for x in range(W + 1):
            corner = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
            value = [u[j][i % W] for i, j in corner] if x < W else [-1] * 4
            if min(value) > 0:
                start = x if start is None else start
                continue
            if start is not None:
                along = range(start, x + 1) if curved else (start, x)
                add([(i, y) for i in along] + [(i, y + 1) for i in reversed(along)])
                start = None
            shape = []
            for k in range(4):
                (x0, y0), (x1, y1), v, w = corner[k], corner[k - 3], value[k], value[k - 3]
                if v > 0:
                    shape.append((x0, y0))
                if (v > 0) != (w > 0):
                    shape.append((x0 + (x1 - x0) * v / (v - w), y0 + (y1 - y0) * v / (v - w)))
            if shape:
                add(shape)
    return "".join(out)


def svg_vision():
    (first, second), (third, _) = grow(*SHOWN[:2]), grow(*SHOWN[2:])
    out = []
    for k, (u, name) in enumerate(((first, "dots: the Flower's grid"), (second, "stripes"),
                                   (third, "holes: honeycomb"))):
        left, cx, cy = 20 + 300 * k, 160 + 300 * k, 380
        flat = region(u, lambda x, y: (left + x * 280 / W, 60 + y * 280 / W), False)
        seen = region(u, lambda x, y: (cx + 140 * exp((y - H + 1) * 2 * pi / W) * cos(2 * pi * x / W),
                                       cy + 140 * exp((y - H + 1) * 2 * pi / W) * sin(2 * pi * x / W)), True)
        out.append(f'<rect x="{left}" y="60" width="280" height="{(H - 1) * 280 / W:.1f}" fill="#22333b"/>'
                   f'<circle cx="{cx}" cy="{cy}" r="140" fill="#22333b"/>'
                   f'<path d="{flat}{seen}" fill="#f2c14e" stroke="#f2c14e" stroke-width="0.5"/>'
                   f'<text x="{cx}" y="42" text-anchor="middle" font-size="17">{name}</text>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 560" width="920" height="560" '
            'font-family="Georgia, serif" fill="#22333b">\n<title>What a model brain draws from noise</title>\n'
            '<rect width="100%" height="100%" fill="#fbf8f1"/>\n' + "\n".join(out)
            + '\n<text x="460" y="220" text-anchor="middle" font-size="14">above: the sheet of cells. '
              "Below: the same thing as it would be seen.</text>\n</svg>\n")


def flower_circles(p, q, size):
    """[(centre, radius, colour)] for one full turn of the Flower swell(p, q), out to the given size."""
    a, b = swell(p, q)
    c, r = circle_of(a, b)
    out = []
    for m in range(-60, 61):
        for n in range(-60, 61):
            z = m * a + n * b
            if -pi < z.imag <= pi + 1e-9 and -5 < z.real < 2:
                w = cexp(z) * size
                if abs(w) * r > 1.5 and abs(w) * (c - r) < size:
                    # three colours, if they still match after going once round
                    out.append((w * c, abs(w) * r, (m - n) % 3 if (p - q) % 3 == 0 else 0))
    return out


def svg_flowers():
    size, out, ink = 135, [], ("#2f6f73", "#b5452c", "#c08a1e")
    unit = size / 4
    flat = [((m + n * cexp(1j * pi / 3)) * unit, unit, (m - n) % 3) for m in range(-6, 7) for n in range(-6, 7)]
    panels = [("the flat Flower", flat), ("five petals: golden", flower_circles(5, 0, size)),
              ("twelve petals", flower_circles(12, 0, size)), ("5, 8 and 13 spirals", flower_circles(5, 8, size))]
    for k, (name, circles) in enumerate(panels):
        cx, cy = 155 + 300 * (k % 2), 190 + 330 * (k // 2)
        out.append(f'<clipPath id="c{k}"><circle cx="{cx}" cy="{cy}" r="{size}"/></clipPath>'
                   f'<g clip-path="url(#c{k})" fill="none" stroke-width="1">'
                   + "".join(f'<circle cx="{cx + z.real:.2f}" cy="{cy - z.imag:.2f}" r="{r:.2f}" stroke="{ink[t]}"/>'
                             for z, r, t in circles)
                   + f'</g><circle cx="{cx}" cy="{cy}" r="{size}" fill="none" stroke="#22333b"/>'
                     f'<text x="{cx}" y="{cy - size - 14}" text-anchor="middle" font-size="17">{name}</text>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 610 680" width="610" height="680" '
            'font-family="Georgia, serif" fill="#22333b">\n<title>Flowers of Life that swell outwards</title>\n'
            '<rect width="100%" height="100%" fill="#fbf8f1"/>\n' + "\n".join(out) + "\n</svg>\n")


def problems(doc):
    """What docs/VISION.md says the model does, as conditions.  They concern the model, not real brains."""
    rows, swelling = doc["simulation"]["rows"], doc["swelling_flower"]
    dots = [r for r in rows if r["bias"] >= .5 and r["drive"] == 1.1]
    return gate.unmet({
        "no bias gives stripes": all(max(r["islands"]) < 20 for r in rows if r["bias"] == 0),
        "bias and gentle drive give dots": len(dots) == 3 and all(min(r["islands"]) > 35 for r in dots),
        "the dots are six-fold, not four-fold": all(s > .55 and s > f for r in dots
                                                    for s, f in zip(r["sixness"], r["fourness"])),
        "swelling circles pass through six neighbours": all(s["worst error"] == "below 1e-9"
                                                            for s in swelling["spirals"]),
        "a small swelling is the motion z^3 - conj(z)": doc["mismatch with the motion z^3 - conj(z)"]["0.01"] < 1e-3})


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--write"]):
        print(__doc__)
        return 2
    doc = run()
    text = sy.dumps(doc)

    def save():
        RESULT.write_text(text, encoding="utf-8")
        for name, draw in RENDERS.items():
            (RESEARCH / "renders" / name).write_text(draw(), encoding="utf-8")
    return gate.finish(text, problems(doc), save if argv else None)


if __name__ == "__main__":
    raise SystemExit(main())
