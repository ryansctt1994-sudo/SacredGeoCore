"""How often does loom-bridge's round(x, 12) canonicalisation fail to absorb the
3.11 (left fold) vs 3.12+ (Neumaier) sum() difference, across seeds and trial
counts?  Runs in ONE interpreter by emulating both reductions explicitly."""
import json, math, random, sys
from multiprocessing import Pool
sys.path.insert(0, sys.argv[1])
from research.lab import mythic_compression_demo as m
spec = json.loads(m.PREREG.read_text())
original, salient = m._event(spec)
FC = spec["event_model"]["feature_count"]; G = spec["transmission"]["generations"]

def left(xs):
    s = 0.0
    for x in xs: s += x
    return s
def neumaier(xs):  # CPython >=3.12 float path of builtin sum()
    s = 0.0; c = 0.0
    for x in xs:
        t = s + x
        c += (s - t) + x if abs(s) >= abs(x) else (x - t) + s
        s = t
    return s + c if c and math.isfinite(c) else s

NS = (50, 100, 200, 300, 400, 500, 1000)
def one(args):
    seed, selected = args
    rng = random.Random(seed); rows = []
    for _ in range(max(NS)):
        rows.append(m._metrics(m._transmit(original, salient, feature_count=FC, generations=G, rng=rng, selected=selected), original, salient))
    res = []
    for n in NS:
        for k in rows[0]:
            xs = [r[k] for r in rows[:n]]
            a, b = left(xs) / n, neumaier(xs) / n
            res.append((seed, selected, n, k, a != b, round(a, 12) != round(b, 12)))
    return res

if __name__ == "__main__":
    # self-check emulation against the running interpreter's builtin sum()
    r = random.Random(1); xs = [r.random() / 7 for _ in range(1000)]
    ref = neumaier if sys.version_info >= (3, 12) else left
    assert sum(xs) == ref(xs) and sum([0.1] * 10) == ref([0.1] * 10), "emulation mismatch"
    seeds = range(int(sys.argv[2]), int(sys.argv[3]))
    with Pool() as p:
        out = [x for chunk in p.map(one, [(s, sel) for s in seeds for sel in (False, True)]) for x in chunk]
    raw = sum(o[4] for o in out); canon = sum(o[5] for o in out)
    print(json.dumps({"python": sys.version.split()[0], "seeds": [seeds.start, seeds.stop], "trial_counts": NS,
                      "field_cases": len(out), "raw_float_differs": raw, "round12_still_differs": canon,
                      "round12_failures": [o[:4] for o in out if o[5]][:20]}, indent=1))
