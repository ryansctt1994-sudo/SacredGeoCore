"""Can points that start the same grow different roles, and what does it take: flaws, learning or competition?

    python -m research.lab.roles            # recompute everything and print it (about 30 seconds on 4 cores)
    python -m research.lab.roles --write    # rewrite the snapshot and the picture

The guesses were committed before this program existed.  See docs/ROLES.md.
A toy model in floating point.  Nothing here measures consciousness.
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from math import sqrt
from pathlib import Path
from random import Random

from research.lab import gate, mercurius as me, sriyantra as sy

RESEARCH = Path(__file__).resolve().parents[1]
RESULT = RESEARCH / "results" / "roles_v0.1.json"
EVENTS, STEPS, NOISE, RATE, FAIR, HANDICAP = 8, 8, 0.2, 0.05, 1 / 6, 0.02
TEST_NOISE = 1.0                                          # 0.2 at first: too easy, see docs/ROLES.md
LIFE, REGROWTH, RESET, LIVES, TESTS, WORLDS = 2000, 1000, 9, 3, 400, range(1, 21)
LATER = range(21, 41)
SHAPES = {"Flower": lambda world: me.flower(3), "Flower, two cuts": lambda world: me.two_cuts(me.flower(3), world),
          "random, same degrees": lambda world: me.rewired(me.flower(3), world)}
ARMS = {"no learning": (False, False), "learning": (True, False), "learning and competition": (True, True)}
START = [0.5] * 4


# ------------------------------------------------------------ what each point hears
def wave_step(near, scale, psi):
    """0.95 exp(-iH) psi, from the power series, with H = [[L, 1/2], [1/2, -L]] and L over its mean degree."""
    n = len(near)
    term = total = psi
    for order in range(1, 30):
        lap = [scale * (len(near[i]) * u[i] - sum(u[j] for j in near[i]))
               for u in (term[:n], term[n:]) for i in range(n)]
        term = [-1j / order * (lap[i] + me.KAPPA * term[n + i]) for i in range(n)] + \
               [-1j / order * (me.KAPPA * term[i] - lap[n + i]) for i in range(n)]
        total = [a + b for a, b in zip(total, term)]
    return [me.KEEP * z for z in total]


def hearing(graph, world):
    """heard[event][point] = 4 numbers: the wave at that place in both halves, scaled to an average loudness of 1."""
    near, n, rng = me.neighbours(graph), graph[0], Random(f"world {world}")
    heard = []
    for _ in range(EVENTS):
        psi = [0j] * (2 * n)
        for _ in range(STEPS):
            psi = wave_step(near, n / (2 * len(graph[1])), psi)
            psi[0] += rng.gauss(0, 1)
        heard.append([(psi[i].real, psi[i].imag, psi[n + i].real, psi[n + i].imag) for i in range(n)])
    loud = [sqrt(sum(x * x for event in heard for x in event[i]) / EVENTS) for i in range(n)]
    return [[tuple(x / loud[i] for x in event[i]) for i in range(n)] for event in heard]


# ------------------------------------------------------------ living, and what comes of it
def newborn(n):
    return [START[:] for _ in range(n)], [0.0] * n


def live(near, heard, mind, rng, count, competing, noise=NOISE):
    """Let the points learn from `count` random events.  Changes `mind`, which is (weights, handicaps)."""
    (weights, handicap), gauss = mind, rng.gauss
    for _ in range(count):
        event = heard[rng.randrange(EVENTS)]
        if noise:
            event = [(a + gauss(0, noise), b + gauss(0, noise), c + gauss(0, noise), d + gauss(0, noise))
                     for a, b, c, d in event]
        answers = [p * a + q * b + r * c + s * d for (p, q, r, s), (a, b, c, d) in zip(weights, event)]
        answers = [x if x > 0 else 0.0 for x in answers]
        if competing:
            score = [x - h for x, h in zip(answers, handicap)]
            wins = [x >= max(score[j] for j in js) for x, js in zip(score, near)]
            for i, won in enumerate(wins):
                handicap[i] += HANDICAP * (won - FAIR)
        for i, x in enumerate(answers):
            if x and (not competing or wins[i]):
                (p, q, r, s), (a, b, c, d), x = weights[i], event[i], RATE * x
                p, q, r, s = p + x * a, q + x * b, r + x * c, s + x * d
                size = sqrt(p * p + q * q + r * r + s * s)
                weights[i] = [p / size, q / size, r / size, s / size]


def responses(weights, event):
    return [max(0.0, sum(a * b for a, b in zip(w, x))) for w, x in zip(weights, event)]


def roles(weights, heard):
    """For each point, its noise-free response to every event, less its mean."""
    out = []
    for row in zip(*(responses(weights, event) for event in heard)):
        mean = sum(row) / EVENTS
        out.append([x - mean for x in row])
    return out


def alike(one, two):
    """Mean over points of the correlation between two lists of roles.

    A point that answers no event at all is silent.  Two silent roles are the same (1), a silent one and another are not (0).
    """
    total = 0
    for a, b in zip(one, two):
        size, other = sum(x * x for x in a), sum(x * x for x in b)
        if size and other:
            total += sum(x * y for x, y in zip(a, b)) / sqrt(size * other)
        else:
            total += size == other
    return total / len(one)


def telling_apart(weights, heard, rng):
    patterns, good = [responses(weights, event) for event in heard], 0
    for _ in range(TESTS):
        k = rng.randrange(EVENTS)
        r = responses(weights, [[x + rng.gauss(0, TEST_NOISE) for x in place] for place in heard[k]])
        miss = [sum((a - b) ** 2 for a, b in zip(r, p)) for p in patterns]
        good += miss.index(min(miss)) == k
    return good / TESTS


def setting(shape, world, same_place):
    graph = SHAPES[shape](world)
    near, heard = me.neighbours(graph), hearing(graph, world)
    if same_place:
        place = Random(f"place {world}").randrange(len(near))
        heard = [[event[place]] * len(near) for event in heard]
    return near, heard


def favourites(same_place, world=LATER[0]):
    """The event, 1 to 8, that each point of the perfect Flower answers most after each of its lives (0: silent)."""
    near, heard = setting("Flower", world, same_place)
    out = []
    for life in range(LIVES):
        mind, rng = newborn(len(near)), Random(f"life {world} {life}")
        for _ in range(2):
            live(near, heard, mind, rng, LIFE // 2, True)
        rows = zip(*(responses(mind[0], event) for event in heard))
        out.append([row.index(max(row)) + 1 if max(row) else 0 for row in rows])
    return out


def study(job):
    """One shape in one world, in all three arms: the numbers defined in docs/ROLES.md.

    With same_place, every point hears what one point, drawn at random, would hear.
    """
    shape, world, same_place = job
    near, heard = setting(shape, world, same_place)
    out = {}
    for arm, (learning, competing) in ARMS.items():
        half, end, minds = [], [], []
        for life in range(LIVES if learning else 1):
            mind, rng = newborn(len(near)), Random(f"life {world} {life}")
            for stage in (half, end):
                if learning:
                    live(near, heard, mind, rng, LIFE // 2, competing)
                stage.append(roles(mind[0], heard))
            minds.append(mind)
        pairs = [(a, b) for a in range(len(end)) for b in range(a)]
        lasting = sum(map(alike, half, end)) / len(end)
        fated = sum(alike(end[a], end[b]) for a, b in pairs) / len(pairs) if pairs else 1.0
        row = {"lasting": lasting, "fated": fated, "individuality": lasting - fated,
               "telling events apart": sum(telling_apart(mind[0], heard, Random(f"test {world}")) for mind in minds)
                                       / len(minds)}
        if learning:
            rng, (weights, handicap) = Random(f"reset {world}"), minds[0]
            gone = rng.sample(range(len(near)), RESET)
            for i in gone:
                weights[i], handicap[i] = START[:], 0.0
            live(near, heard, minds[0], rng, REGROWTH, competing)
            now = roles(weights, heard)
            pick = lambda which: [which[i] for i in gone]
            own = alike(pick(now), pick(end[0]))
            others = sum(alike(pick(now), pick(e)) for e in end[1:]) / (LIVES - 1)
            row.update({"regrowth, own old role": own, "regrowth, role in another life": others})
        out[arm] = row
    return out


# ------------------------------------------------------------ guess 1: how small a difference is enough?
def kinds():
    """For each of the 37 points, which of the 6 kinds it is; its distance from the centre decides."""
    seen = {}
    return [seen.setdefault(round(x * x + y * y), len(seen)) for x, y in me.places(3)]


def different(weights, apart=0.01):
    """How many weight vectors are left when those closer than `apart` count as one."""
    found = []
    for w in weights:
        if all(sum((a - b) ** 2 for a, b in zip(w, v)) > apart ** 2 for v in found):
            found.append(w)
    return len(found)


def nudge(world):
    """Lives without noise in a perfectly symmetric Flower: different weights at the end, for each point nudged."""
    graph, kind = me.flower(3), kinds()
    near, first = me.neighbours(graph), [kind.index(k) for k in range(6)]
    heard = [[event[first[k]] for k in kind] for event in hearing(graph, world)]      # copies hear exactly the same
    out = {}
    for arm in ("learning", "learning and competition"):
        row = []
        for point in [None] + first:
            mind = newborn(len(near))
            if point is not None:
                mind[0][point][0] += 1e-12
            live(near, heard, mind, Random(f"life {world} 0"), LIFE, ARMS[arm][1], noise=0)
            row.append(different(mind[0]) if point is not None else len(set(map(tuple, mind[0]))))
        out[arm] = row
    return out


# ------------------------------------------------------------ the comparison
def judge(found, nudged):
    """The guesses of docs/ROLES.md, with the rule fixed there: at least 16 of 20 worlds in every shape named."""
    worlds, need = list(WORLDS), 16
    get = lambda shape, arm, key: [found[shape, w][arm][key] for w in worlds]
    wins = lambda a, b: sum(x > y for x, y in zip(a, b))
    both, alone, single = "learning and competition", "learning", "individuality"
    more = {s: wins(get(s, both, single), get(s, alone, single)) for s in SHAPES}
    use = {s: wins(get(s, both, "telling events apart"), get(s, alone, "telling events apart")) for s in SHAPES}
    mean = {s: round(sum(get(s, alone, single)) / len(worlds), 3) for s in SHAPES}
    flaws = wins(get("Flower", both, single), get("Flower, two cuts", both, single))
    back = wins(get("Flower", both, "regrowth, own old role"), get("Flower", both, "regrowth, role in another life"))
    split = sum(any(n > 6 for n in nudged[w][both][1:]) for w in worlds)
    return {
        "1. a nudge of 1e-12 breaks the symmetry": {"worlds": split, "holds": split >= need},
        "2. learning alone gives no individuality": {"mean": mean, "holds": max(mean.values()) < .1},
        "3. competition gives more individuality": {"worlds": more, "holds": min(more.values()) >= need},
        "4. perfect Flower more individual than two cuts": {"worlds": flaws, "holds": flaws >= need},
        "5. reset points return to their own old role": {"worlds": back, "holds": back >= need},
        "6. competition tells events apart better": {"worlds": use, "holds": min(use.values()) >= need}}


def placeless(after):
    """Added after seeing the comparison: what if every point hears the wave from the same place?"""
    out = {}
    for arm in list(ARMS)[1:]:
        for same, name in ((False, "own place"), (True, "same place")):
            rows = [after["Flower", w, same][arm] for w in LATER]
            out[f"{arm}, {name}"] = {key: round(sum(row[key] for row in rows) / len(rows), 3) for key in rows[0]}
        out[f"{arm}: worlds more individual when hearing the same place"] = sum(
            after["Flower", w, True][arm]["individuality"] > after["Flower", w, False][arm]["individuality"]
            for w in LATER)
        out[f"{arm}, same place: worlds where reset points return to their own old role"] = sum(
            after["Flower", w, True][arm]["regrowth, own old role"]
            > after["Flower", w, True][arm]["regrowth, role in another life"] for w in LATER)
    return out


def run():
    jobs = [(shape, world, False) for world in WORLDS for shape in SHAPES]
    later = [("Flower", world, same) for world in LATER for same in (False, True)]
    with ProcessPoolExecutor() as pool:
        nudged, after = pool.map(nudge, WORLDS), pool.map(study, later)
        found = {job[:2]: row for job, row in zip(jobs, pool.map(study, jobs))}
        nudged, after = dict(zip(WORLDS, nudged)), dict(zip(later, after))
    means = {shape: {arm: {key: round(sum(found[shape, w][arm][key] for w in WORLDS) / len(WORLDS), 3)
                           for key in found[shape, WORLDS[0]][arm]} for arm in ARMS} for shape in SHAPES}
    return {"added afterwards, perfect Flower, worlds 21-40": placeless(after),
            "favourite events in world 21, three lives with competition":
                {"own place": favourites(False), "same place": favourites(True)},
            "means over 20 worlds": means, "guesses": judge(found, nudged),
            "perfect symmetry, no noise: different weights at the end": {arm: {
                "no nudge": me.tally([nudged[w][arm][0] for w in WORLDS]),
                "nudged point of kind 1 to 6, worlds with more than 6":
                    [sum(nudged[w][arm][k] > 6 for w in WORLDS) for k in range(1, 7)],
                "most seen": max(max(nudged[w][arm][1:]) for w in WORLDS)} for arm in list(ARMS)[1:]}}


# ------------------------------------------------------------ the picture
def svg(doc):
    ink, line, blue, red, unit = "#22333b", "#8a8577", "#2f6fb0", "#b5452c", 36
    graph, spots = me.flower(3), me.places(3)
    text = lambda x, y, words, size=14, colour=ink, anchor="middle": (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" fill="{colour}">{words}</text>')
    out = [text(460, 34, "Three lives in the same world", 20),
           text(460, 56, "the number is the event a point answers most; red: not the same as in the first life", 14)]
    rows = (("own place", "Each point hears the wave at its own place"),
            ("same place", "Every point hears the wave from one and the same place"))
    for k, (key, title) in enumerate(rows):
        lives, cy = doc["favourite events in world 21, three lives with competition"][key], 235 + 320 * k
        out.append(text(460, cy - 134, title, 17))
        for j, life in enumerate(lives):
            cx = 160 + 300 * j
            at = [(cx + unit * x, cy - unit * y) for x, y in spots]
            for a, b in sorted(graph[1]):
                out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s"/>' % (*at[a], *at[b], line))
            for (x, y), mine, first in zip(at, life, lives[0]):
                out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{blue if mine == first else red}" '
                           'stroke="#fbf8f1" stroke-width="2"/>' + text(x, y + 4.5, mine or "–", 13, "#ffffff"))
            changed = sum(a != b for a, b in zip(life, lives[0]))
            out.append(text(cx, cy + 142, "first life" if j == 0 else
                            f"{('second', 'third')[j - 1]} life: {changed} of 37 changed"))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 720" width="920" height="720" '
            'font-family="Georgia, serif">\n<title>Roles decided by place, and roles decided by life</title>\n'
            '<rect width="100%" height="100%" fill="#fbf8f1"/>\n' + "\n".join(out) + "\n</svg>\n")


def problems(doc):
    """What docs/ROLES.md says, as conditions; that includes the guesses that failed."""
    held = {name[0]: row["holds"] for name, row in doc["guesses"].items()}
    still, later = doc["perfect symmetry, no noise: different weights at the end"], doc[
        "added afterwards, perfect Flower, worlds 21-40"]
    split = still["learning and competition"]["nudged point of kind 1 to 6, worlds with more than 6"]
    return gate.unmet({
        "guesses 1, 2 and 6 held": all(held[k] is True for k in "126"),
        "guesses 3, 4 and 5 failed": all(held[k] is False for k in "345"),
        "without a nudge there are 6 kinds for ever": all(row["no nudge"] == {"6": 20} for row in still.values()),
        "a nudge matters only for points linked to a copy": split == [0, 0, 20, 0, 0, 20],
        "a nudge without competition does nothing": still["learning"]["most seen"] == 6,
        "place decides most of a role": all(
            row[arm]["fated"] > .85 for row in doc["means over 20 worlds"].values() for arm in row),
        "hearing the same place frees competing points":
            later["learning and competition: worlds more individual when hearing the same place"] == 20,
        "it does not free points that only learn": later["learning, same place"]["individuality"] < .05,
        "it costs them skill": later["learning and competition, same place"]["telling events apart"]
            < later["learning and competition, own place"]["telling events apart"] - .1})


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--write"]):
        print(__doc__)
        return 2
    doc = run()
    text = sy.dumps(doc)

    def save():
        RESULT.write_text(text, encoding="utf-8")
        (RESEARCH / "renders" / "roles.svg").write_text(svg(doc), encoding="utf-8")
    return gate.finish(text, problems(doc), save if argv else None)


if __name__ == "__main__":
    raise SystemExit(main())
