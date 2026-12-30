"""What do the parts proposed for "Mercurius" do: a Flower of Life, counter-rotating waves, memory and dreams?

    python -m research.lab.mercurius            # recompute everything and print it (about 20 seconds on 4 cores)
    python -m research.lab.mercurius --write    # rewrite the snapshot and the picture

The guesses were committed before this program existed.  See docs/MERCURIUS.md.
Dimensions are counted exactly; capacities are floating point.  Nothing here measures consciousness.
"""
from __future__ import annotations

import sys
from cmath import exp as cexp
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from math import sqrt
from operator import mul
from pathlib import Path
from random import Random

from research.lab import gate, sriyantra as sy

RESEARCH = Path(__file__).resolve().parents[1]
RESULT = RESEARCH / "results" / "mercurius_v0.1.json"
PRIME = 2 ** 61 - 1
KEEP, KAPPA, NOISES, DRAWS = 0.95, 0.5, (0.1, 0.01, 0.001), 20
CELLS, MEMORIES, FLIPPED, WEIGHT = 61, 12, 6, 100      # one memory counts as much as 100 dreams
DREAMS = (0, 50, 100, 200, 400, 800, 1600)
ORDER = ("Flower", "square grid", "Flower, two cuts", "random, same degrees")      # as guessed, worst memory first
ARMS = {"weaken": (-1, True), "strengthen": (1, True), "weaken random states": (-1, False)}


# ------------------------------------------------------------ shapes: (number of points, set of links), centre first
def linked(points, steps):
    points = sorted(points, key=lambda p: (p != (0, 0), p))
    at = {p: i for i, p in enumerate(points)}
    return len(points), {(min(i, j), max(i, j)) for (x, y), i in at.items()
                         for a, b in steps for j in [at.get((x + a, y + b))] if j is not None}


def flower(k):
    return linked([(m, n) for m in range(-k, k + 1) for n in range(-k, k + 1) if abs(m + n) <= k],
                  ((1, 0), (0, 1), (1, -1)))


def square37():
    return linked([(x, y) for x in range(-3, 4) for y in range(-3, 4) if x * x + y * y <= 10], ((1, 0), (0, 1)))


def neighbours(graph):
    n, links = graph
    out = [[] for _ in range(n)]
    for i, j in links:
        out[i].append(j)
        out[j].append(i)
    return out


def connected(graph):
    near, seen, edge = neighbours(graph), {0}, [0]
    while edge:
        for j in near[edge.pop()]:
            if j not in seen:
                seen.add(j)
                edge.append(j)
    return len(seen) == graph[0]


def cut(graph, *links):
    return graph[0], graph[1] - set(links)


def two_cuts(graph, seed):
    return cut(graph, *Random(seed).sample(sorted(graph[1]), 2))


def rewired(graph, seed):
    """A random connected graph in which every point keeps its number of links."""
    rng, (n, links) = Random(seed), graph
    while True:
        links = sorted(links)
        for _ in range(20 * len(links)):
            i, j = rng.sample(range(len(links)), 2)
            (a, b), (c, d) = links[i], links[j]
            if rng.random() < .5:
                c, d = d, c
            new = (min(a, d), max(a, d)), (min(c, b), max(c, b))
            if len({a, b, c, d}) == 4 and new[0] not in links and new[1] not in links:
                links[i], links[j] = new
        if connected((n, set(links))):
            return n, set(links)


# ------------------------------------------------------------ how many dimensions one point can reach, exactly
def reach(graph, start=0, halves=1, kappa=1):
    """Dimension of the span of b, Hb, H^2 b, ... counted modulo a prime, so never more than the true value.

    With halves=1, H is the Laplacian L.  With halves=2, H = [[L, kappa], [kappa, -L]].
    """
    near, n = neighbours(graph), graph[0]
    lap = lambda u: [len(near[i]) * u[i] - sum(u[j] for j in near[i]) for i in range(n)]
    v = [int(i == start) for i in range(halves * n)]
    basis = {}
    while True:
        w = v[:]
        for lead, row in basis.items():
            if w[lead]:
                f = w[lead]
                w = [(x - f * y) % PRIME for x, y in zip(w, row)]
        lead = next((i for i, x in enumerate(w) if x), None)
        if lead is None:
            return len(basis)
        inverse = pow(w[lead], -1, PRIME)
        basis[lead] = [x * inverse % PRIME for x in w]
        a = lap(v[:n])
        if halves == 2:
            b = lap(v[n:])
            v = [(x + kappa * y) % PRIME for x, y in zip(a, v[n:])] + \
                [(kappa * x - y) % PRIME for x, y in zip(v[:n], b)]
        else:
            v = [x % PRIME for x in a]


def orbits(k):
    """Kinds of point in a Flower with k rings, when turned and mirrored copies count as one kind."""
    return 1 + sum(j // 2 + 1 for j in range(1, k + 1))


def tally(values):
    return {str(v): values.count(v) for v in sorted(set(values))}


def dimensions():
    small, links = flower(2), sorted(flower(2)[1])
    return {
        "rings, points, kinds of point, reached from the centre":
            [[k, flower(k)[0], orbits(k), reach(flower(k))] for k in range(1, 7)],
        "19-point Flower": {
            "from each point": tally([reach(small, s) for s in range(19)]),
            "from the centre after one cut, by number of cuts": tally([reach(cut(small, e)) for e in links]),
            "from the centre after two cuts, by number of pairs":
                tally([reach(cut(small, *pair)) for pair in combinations(links, 2)]),
            "both halves, from the centre of one": reach(small, halves=2),
            "random graphs with the same degrees": tally([reach(rewired(small, s)) for s in range(100)])}}


# ------------------------------------------------------------ memory of a wave with noise
def modes(graph):
    """[(eigenvalue of L / mean degree, squared share of every point in it)], by Jacobi rotations."""
    n, links = graph
    scale, near = n / (2 * len(links)), neighbours(graph)
    a = [[scale * (len(near[i]) if i == j else -(j in near[i])) for j in range(n)] for i in range(n)]
    v = [[float(i == j) for j in range(n)] for i in range(n)]
    while sum(a[i][j] ** 2 for i in range(n) for j in range(i)) > 1e-24:
        for p in range(n):
            for q in range(p + 1, n):
                if abs(a[p][q]) > 1e-15:
                    t = (a[q][q] - a[p][p]) / (2 * a[p][q])
                    t = (1 if t >= 0 else -1) / (abs(t) + sqrt(t * t + 1))
                    c = 1 / sqrt(t * t + 1)
                    s = t * c
                    ap, aq = a[p], a[q]
                    a[p], a[q] = [c * x - s * y for x, y in zip(ap, aq)], [s * x + c * y for x, y in zip(ap, aq)]
                    for row in a:
                        row[p], row[q] = c * row[p] - s * row[q], s * row[p] + c * row[q]
                    vp, vq = v[p], v[q]
                    v[p], v[q] = [c * x - s * y for x, y in zip(vp, vq)], [s * x + c * y for x, y in zip(vp, vq)]
    return [(max(a[i][i], 0.0), [x * x for x in v[i]]) for i in range(n)]


def trace_of_inverse(m):
    n = len(m)
    m = [row[:] for row in m]
    for k in range(n):                                    # Gauss-Jordan in place; m is positive definite
        pivot = 1 / m[k][k]
        top = m[k] = [x * pivot for x in m[k]]
        top[k] = pivot
        for i in range(n):
            if i != k:
                f = m[i][k]
                row = m[i]
                row[k] = 0
                m[i] = [x - f * y for x, y in zip(row, top)]
    return sum(m[i][i].real for i in range(n))


def capacity(spectrum, start=0, noises=NOISES):
    """Jaeger's memory capacity: the sum over all delays of how well the past input can be read off the state.

    In the basis of modes the past inputs give the covariance S below, noise adds nu to its diagonal,
    and the sum over delays is trace(S (S + nu)^-1).
    """
    waves = []
    for lam, share in spectrum:
        w = sqrt(lam * lam + KAPPA * KAPPA)
        waves += [(w, share[start] * (1 + lam / w) / 2), (-w, share[start] * (1 - lam / w) / 2)]
    waves = [(w, p) for w, p in waves if p > 1e-20]
    s = [[sqrt(p * q) / (1 - KEEP ** 2 * cexp(-1j * (w - x))) for x, q in waves] for w, p in waves]
    out = []
    for noise in noises:
        nu = noise ** 2 / (1 - KEEP ** 2)
        out.append(len(s) - nu * trace_of_inverse([[x + nu * (i == j) for j, x in enumerate(row)]
                                                   for i, row in enumerate(s)]))
    return out


def shapes():
    big = flower(3)
    return ([("Flower", big), ("square grid", square37())]
            + [("Flower, two cuts", two_cuts(big, s)) for s in range(DRAWS)]
            + [("random, same degrees", rewired(big, s)) for s in range(DRAWS)])


def _wave(item):
    name, graph = item
    return name, 2 * reach(graph), capacity(modes(graph))


def summary(rows):
    out = {}
    for name in dict.fromkeys(r[0] for r in rows):
        part = [r for r in rows if r[0] == name]
        out[name] = {"dimensions reached, both halves": tally([r[1] for r in part])}
        for i, noise in enumerate(NOISES):
            values = [r[2][i] for r in part]
            out[name][f"noise {noise}"] = {"mean": round(sum(values) / len(values), 2),
                                           "least": round(min(values), 2), "most": round(max(values), 2)}
    return out


# ------------------------------------------------------------ dreams; every number is a whole number
def settle(w, s, rng):
    s = s[:]
    field = [sum(map(mul, row, s)) for row in w]
    order = list(range(CELLS))
    while True:
        rng.shuffle(order)
        calm = True
        for i in order:
            if field[i] * s[i] < 0:
                s[i], calm = -s[i], False
                field = [f + 2 * s[i] * x for f, x in zip(field, w[i])]
        if calm:
            return s


def store(w, s, amount):
    for i, x in enumerate(s):
        plus = amount * x
        w[i] = [a + plus * y for a, y in zip(w[i], s)]
        w[i][i] = 0


def recalled(w, memories, seed):
    rng, good = Random(f"recall {seed}"), 0
    for m in memories:
        cue = m[:]
        for i in rng.sample(range(CELLS), FLIPPED):
            cue[i] = -cue[i]
        good += sum(map(mul, settle(w, cue, rng), m)) >= .95 * CELLS
    return good


def learn(seed):
    rng = Random(f"memories {seed}")
    memories = [[rng.choice((-1, 1)) for _ in range(CELLS)] for _ in range(MEMORIES)]
    w = [[0] * CELLS for _ in range(CELLS)]
    for m in memories:
        store(w, m, WEIGHT)
    return w, memories


def first_dreams(seed, count=100):
    """Dreams of a memory that no dream has changed yet: how many are a stored memory, or its exact opposite?"""
    (w, memories), rng = learn(seed), Random(f"first dreams {seed}")
    found = [settle(w, [rng.choice((-1, 1)) for _ in range(CELLS)], rng) for _ in range(count)]
    return sum(max(abs(sum(map(mul, s, m))) for m in memories) >= .95 * CELLS for s in found) / count


def sleep(job):
    """How many of the memories are recalled after 0, 50, 100, ... dreams."""
    arm, seed = job
    sign, settles = ARMS[arm]
    w, memories = learn(seed)
    rng, out = Random(f"dreams {seed}"), []
    for night in range(DREAMS[-1] + 1):
        if night in DREAMS:
            out.append(recalled(w, memories, seed))
        s = [rng.choice((-1, 1)) for _ in range(CELLS)]
        store(w, settle(w, s, rng) if settles else s, sign)
    return out


def dreams(pool):
    tried = list(pool.map(sleep, [("weaken", s) for s in range(1, 11)]))
    totals = [sum(column) for column in zip(*tried)]
    best = totals.index(max(totals))
    jobs = [(arm, s) for arm in ARMS for s in range(11, 31)]
    found = list(pool.map(sleep, jobs))
    curves = {arm: [list(c) for c in zip(*(f for f, j in zip(found, jobs) if j[0] == arm))] for arm in ARMS}
    share = lambda column: round(sum(column) / len(column) / MEMORIES, 3)
    before = curves["weaken"][0]
    real = list(pool.map(first_dreams, range(11, 31)))
    return {"share of first dreams that are a memory or its opposite, seeds 11-30": round(sum(real) / len(real), 3),
            "dreams tried": list(DREAMS), "chosen on seeds 1-10": DREAMS[best],
            "share recalled, seeds 1-10, weaken": [share(c) for c in zip(*tried)],
            "share recalled, seeds 11-30": {arm: [share(c) for c in columns] for arm, columns in curves.items()},
            "at the chosen number, seeds 11-30": {arm: {
                "seeds better": sum(b > a for a, b in zip(before, c[best])),
                "seeds worse": sum(b < a for a, b in zip(before, c[best]))} for arm, c in curves.items()}}


def _everywhere(item):
    name, graph = item
    spectrum = modes(graph)
    rows = [capacity(spectrum, start, NOISES[:2]) for start in range(graph[0])]
    return name, [sum(column) / len(column) for column in zip(*rows)]


def everywhere(found):
    """Added after seeing the results: the mean over all 37 places to listen from, not only the centre."""
    out = {}
    for name in dict.fromkeys(name for name, _ in found):
        part = [values for n, values in found if n == name]
        out[name] = {f"noise {noise}": round(sum(v[i] for v in part) / len(part), 2)
                     for i, noise in enumerate(NOISES[:2])}
    return out


def crossing(graph):
    """Largest share of the roughest pattern that ever gets into the other, counter-rotating half."""
    rough = max(lam for lam, _ in modes(graph))
    return round(KAPPA ** 2 / (rough ** 2 + KAPPA ** 2), 3)


def run():
    with ProcessPoolExecutor() as pool:
        exact, every = pool.submit(dimensions), shapes()
        waves = pool.map(_wave, every)
        spread = pool.map(_everywhere, every[:7] + every[2 + DRAWS:7 + DRAWS])
        night = dreams(pool)
        return {"dimensions": exact.result(), "wave memory, 37 points": summary(list(waves)), "dreams": night,
                "wave memory, mean over all places (not guessed beforehand)": everywhere(list(spread)),
                "roughest pattern of the 37-point Flower: share that crosses": crossing(every[0][1])}


# ------------------------------------------------------------ the picture
INK, FAINT, BLUE, RED, GREY = "#22333b", "#d9d3c5", "#2f6fb0", "#b5452c", "#8a8577"


def shown_cuts():
    small = flower(2)
    return next(pair for pair in combinations(sorted(small[1]), 2) if reach(cut(small, *pair)) == 19)


def places(k):
    points = [(m, n) for m in range(-k, k + 1) for n in range(-k, k + 1) if abs(m + n) <= k]
    return [(m + n / 2, n * sqrt(3) / 2) for m, n in sorted(points, key=lambda p: (p != (0, 0), p))]


def text(x, y, words, size=14, anchor="middle", colour=INK):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" fill="{colour}">{words}</text>'


def svg_flower(cx, cy, title, note, cuts):
    unit, spots, small = 56, places(2), flower(2)
    at = [(cx + unit * x, cy - unit * y) for x, y in spots]
    kind = {}
    names = [i + 1 if cuts else kind.setdefault((round(x * x + y * y, 6)), len(kind) + 1)
             for i, (x, y) in enumerate(spots)]
    out = [text(cx, cy - 178, title, 17), text(cx, cy + 186, note)]
    out += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{unit}" fill="none" stroke="{FAINT}"/>' for x, y in at]
    for i, j in sorted(small[1]):
        style = f'stroke="{RED}" stroke-width="3" stroke-dasharray="3 5"' if (i, j) in cuts else f'stroke="{GREY}"'
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" %s/>' % (*at[i], *at[j], style))
    for (x, y), name in zip(at, names):
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="{BLUE}" stroke="#fbf8f1" stroke-width="2"/>'
                   + text(x, y + 4.5, name, 13, colour="#ffffff"))
    return "".join(out)


def svg_bars(doc, left, top):
    out = [text(left, top, "Memory heard from the centre", 17, "start"),
           text(left, top + 20, "past inputs that can be read back, noise 0.01, 37 points", 13, "start")]
    for k, name in enumerate(ORDER):
        y, value = top + 62 + 46 * k, doc["wave memory, 37 points"][name]["noise 0.01"]["mean"]
        x, end = left + 150, left + 150 + 7 * value
        out.append(text(x - 10, y + 5, name, 14, "end")
                   + f'<path d="M{x} {y - 10}H{end - 4:.1f}q4 0 4 4v12q0 4 -4 4H{x}Z" fill="{BLUE}"/>'
                   + text(end + 8, y + 5, f"{value:.1f}", 14, "start"))
    out.append(f'<line x1="{left + 150}" y1="{top + 40}" x2="{left + 150}" y2="{top + 222}" stroke="{GREY}"/>')
    return "".join(out)


def svg_dreams(doc, left, top):
    x, y = lambda d: left + 45 + d * 250 / DREAMS[-1], lambda share: top + 222 - 170 * share
    out = [text(left, top, "Memories recalled after dreaming", 17, "start"),
           text(left, top + 20, "share of 12 memories, mean of 20 runs", 13, "start")]
    for share in (0, .5, 1):
        out.append(f'<line x1="{x(0)}" y1="{y(share):.1f}" x2="{x(1600)}" y2="{y(share):.1f}" stroke="{FAINT}"/>'
                   + text(x(0) - 10, y(share) + 5, f"{share:.0%}", 13, "end"))
    out += [text(x(d), y(0) + 20, d, 13) for d in (0, 400, 800, 1600)] + [text(x(800), y(0) + 40, "dreams", 13)]
    names = {"weaken": ("dreams weaken", BLUE, 800, -14), "strengthen": ("dreams strengthen", RED, 800, -10),
             "weaken random states": ("control: random states", GREY, 800, 20)}
    for arm, (name, colour, d, lift) in names.items():
        curve = doc["dreams"]["share recalled, seeds 11-30"][arm]
        dots = [(x(a), y(b)) for a, b in zip(DREAMS, curve)]
        out.append(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in dots)}" fill="none" stroke="{colour}" '
                   'stroke-width="2" stroke-linejoin="round"/>'
                   + "".join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4" fill="{colour}" stroke="#fbf8f1"/>'
                             for a, b in dots)
                   + text(x(d), y(curve[DREAMS.index(d)]) + lift, name, 13))
    return "".join(out)


def svg(doc):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 745" width="920" height="745" '
            'font-family="Georgia, serif">\n<title>Two flaws wake the Flower of Life up</title>\n'
            '<rect width="100%" height="100%" fill="#fbf8f1"/>\n' + "\n".join((
                svg_flower(235, 215, "Perfect: 4 kinds of point",
                           "a wave from the centre moves equal numbers equally", ()),
                svg_flower(685, 215, "Two links cut: 19 different points", "the dashed links are cut", shown_cuts()),
                svg_bars(doc, 60, 460), svg_dreams(doc, 540, 460))) + "\n</svg>\n")


def problems(doc):
    """What docs/MERCURIUS.md says, as conditions."""
    small, waves, night = doc["dimensions"]["19-point Flower"], doc["wave memory, 37 points"], doc["dreams"]
    loudest = [waves[name]["noise 0.1"]["mean"] for name in ORDER]
    kinds = doc["dimensions"]["rings, points, kinds of point, reached from the centre"]
    at = night["at the chosen number, seeds 11-30"]
    return gate.unmet({
        "the centre reaches one dimension per kind of point": all(row[2] == row[3] for row in kinds),
        "one point reaches at most 13": max(map(int, small["from each point"])) <= 13,
        "one cut reaches 13 and no more":
            max(map(int, small["from the centre after one cut, by number of cuts"])) == 13,
        "two cuts can reach all 19": "19" in small["from the centre after two cuts, by number of pairs"],
        "the guessed order holds at every noise": all(
            waves[a][f"noise {noise}"]["mean"] < waves[b][f"noise {noise}"]["mean"]
            for noise in NOISES for a, b in zip(ORDER, ORDER[1:])),
        "loud noise hides most of what two cuts promise": loudest[2] - loudest[0] < 10,
        "weakening dreams helped every seed": at["weaken"] == {"seeds better": 20, "seeds worse": 0},
        "strengthening dreams hurt every seed": at["strengthen"] == {"seeds better": 0, "seeds worse": 20},
        "most first dreams are mixtures": night[
            "share of first dreams that are a memory or its opposite, seeds 11-30"] < .5,
        "too many dreams erase everything": night["share recalled, seeds 11-30"]["weaken"][-1] < .05})


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--write"]):
        print(__doc__)
        return 2
    doc = run()
    text = sy.dumps(doc)

    def save():
        RESULT.write_text(text, encoding="utf-8")
        (RESEARCH / "renders" / "mercurius.svg").write_text(svg(doc), encoding="utf-8")
    return gate.finish(text, problems(doc), save if argv else None)


if __name__ == "__main__":
    raise SystemExit(main())
