"""Reproducer in the repo's own terms (GROK-RAVEN audit, 2026-11-30).

Replays the *pre-fix* float pipeline of research/lab/mythic_compression_demo.py
(commit 9ccc6f2) for both channels and prints, per metric:

  rows_sha256  - hash of the per-trial float rows (identical on 3.11/3.12/3.13,
                 so the random stream and the model are not the cause)
  sum          - built-in sum()/n   (the pre-fix reduction; differs 3.11 vs 3.12+)
  naive        - explicit left-to-right += loop /n (3.11 semantics, every version)
  fsum         - math.fsum()/n      (correctly rounded sum of the float rows)
  exact        - float(exact Fraction mean of the integer ratios)

Run from the repo root:  python -m research.audits.py311_mythic_snapshot.repro_mythic_rows
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
from fractions import Fraction

from research.lab import mythic_compression_demo as m


def float_rows(selected: bool, seed: int):
    spec = json.loads(m.PREREG.read_text(encoding="utf-8"))
    original, salient = m._event(spec)
    t = spec["transmission"]
    rng = random.Random(seed)
    rows, exact = [], []
    for _ in range(t["trials"]):
        final = m._transmit(original, salient, feature_count=spec["event_model"]["feature_count"],
                            generations=t["generations"], rng=rng, selected=selected)
        ex = m._metrics(final, original, salient)          # exact Fractions (post-fix)
        exact.append(ex)
        rows.append({k: v.numerator / v.denominator for k, v in ex.items()})  # pre-fix float rows
    return rows, exact


def main() -> None:
    spec = json.loads(m.PREREG.read_text(encoding="utf-8"))
    t = spec["transmission"]
    print("python", sys.version.split()[0])
    for label, selected, seed in (("neutral", False, t["trial_seed_neutral"]),
                                  ("salience_selected", True, t["trial_seed_selected"])):
        rows, exact = float_rows(selected, seed)
        h = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()[:16]
        print(f"[{label}] rows_sha256={h}")
        for k in ("jaccard", "precision", "overall_recall", "salient_recall"):
            vals = [r[k] for r in rows]
            naive = 0.0
            for v in vals:
                naive += v
            n = len(vals)
            ex = sum((e[k] for e in exact), Fraction(0)) / n
            print(f"  {k:15s} sum={sum(vals)/n!r:22} naive={naive/n!r:22} "
                  f"fsum={math.fsum(vals)/n!r:22} exact={float(ex)!r}")


if __name__ == "__main__":
    main()
