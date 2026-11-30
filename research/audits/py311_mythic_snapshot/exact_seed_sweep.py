"""Repeat the 2026-11-30 audit grid on the exact-fraction implementation.

Run from repository root:
    python -m research.audits.py311_mythic_snapshot.exact_seed_sweep

This is a finite regression sweep, not independent R2 reproduction.
"""
import hashlib
import json
import math
import random
import sys
from fractions import Fraction
from multiprocessing import Pool

from research.lab import mythic_compression_demo as m

NS = (50, 100, 200, 300, 400, 500, 1000)
EXPECTED_DIGEST = "fe5e43ac872e8fcd11f8399582492d03e5e5ea3ea5e2cec2fc67093183a7ddbf"
EXPECTED_LEGACY_FAILURES = [[113, True, 200, "precision"], [160, True, 400, "precision"]]


def left(xs):
    s = 0.0
    for x in xs:
        s += x
    return s


def neumaier(xs):
    s = c = 0.0
    for x in xs:
        t = s + x
        c += (s-t)+x if abs(s) >= abs(x) else (x-t)+s
        s = t
    return s+c if c and math.isfinite(c) else s


def one(args):
    seed, selected = args
    spec = json.loads(m.PREREG.read_text(encoding="utf-8"))
    original, salient = m._event(spec)
    rng = random.Random(seed)
    rows = [m._metrics(m._transmit(original, salient,
              feature_count=spec["event_model"]["feature_count"],
              generations=spec["transmission"]["generations"], rng=rng,
              selected=selected), original, salient) for _ in range(max(NS))]
    out = []
    for n in NS:
        prefix = rows[:n]
        a, b = m._mean(prefix), m._mean(prefix[::-1])
        for k, v in a.items():
            xs = [float(r[k]) for r in prefix]
            p, q = left(xs)/n, neumaier(xs)/n
            d = math.lcm(*(r[k].denominator for r in prefix))
            ref = Fraction(sum(r[k].numerator*(d//r[k].denominator) for r in prefix), d*n)
            ok = (type(v) is Fraction and v == b[k] == ref
                  and m._render(v) == float(ref)
                  and m._exact(v) == f"{ref.numerator}/{ref.denominator}")
            out.append([seed, selected, n, k, p != q,
                        round(p,12) != round(q,12), ok, m._exact(v)])
    return out


def main():
    # Check the legacy emulations against the running interpreter.
    rng = random.Random(1)
    xs = [rng.random()/7 for _ in range(1000)]
    ref = neumaier if sys.version_info >= (3,12) else left
    if sum(xs) != ref(xs) or sum([0.1]*10) != ref([0.1]*10):
        raise RuntimeError("legacy summation emulation mismatch")
    with Pool(4) as p:
        rows = [r for group in p.map(one, [(s,a) for s in range(200)
                for a in (False,True)]) for r in group]
    data = [r[:4]+[r[7]] for r in rows]
    result = {
        "python": sys.version.split()[0],
        "seeds": [0,200],
        "trial_counts": NS,
        "field_cases": len(rows),
        "legacy_raw_differences": sum(r[4] for r in rows),
        "legacy_round12_failures": [r[:4] for r in rows if r[5]],
        "exact_failures": [r[:4] for r in rows if not r[6]],
        "exact_fields_sha256": hashlib.sha256(
            json.dumps(data,separators=(",",":")).encode()).hexdigest(),
    }
    print(json.dumps(result, indent=2))
    return int(bool(result["exact_failures"])
               or len(rows) != 11200
               or result["legacy_raw_differences"] != 4613
               or result["legacy_round12_failures"] != EXPECTED_LEGACY_FAILURES
               or result["exact_fields_sha256"] != EXPECTED_DIGEST)


if __name__ == "__main__":
    raise SystemExit(main())
