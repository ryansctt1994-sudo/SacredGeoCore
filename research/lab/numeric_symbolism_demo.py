"""Synthetic numeric-symbolism search-space demo.

This module measures researcher degrees of freedom.  It does not test whether a
tradition's symbolic interpretation is meaningful; it tests how weak "I can derive
the target number" becomes when the permitted arithmetic search space is broad.

The protocol is frozen in data/prereg_numeric_symbolism_demo.json.
"""
from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[2]
PREREG = ROOT / "data" / "prereg_numeric_symbolism_demo.json"


def _combine(left: dict[Fraction, str], right: dict[Fraction, str], max_abs: int) -> dict[Fraction, str]:
    out: dict[Fraction, str] = {}
    for a, ea in left.items():
        for b, eb in right.items():
            candidates = [
                (a + b, f"({ea}+{eb})"),
                (a - b, f"({ea}-{eb})"),
                (b - a, f"({eb}-{ea})"),
                (a * b, f"({ea}*{eb})"),
            ]
            if b:
                candidates.append((a / b, f"({ea}/{eb})"))
            if a:
                candidates.append((b / a, f"({eb}/{ea})"))
            for value, expr in candidates:
                if abs(value) <= max_abs and value not in out:
                    out[value] = expr
    return out


def reachable(palette: list[int], max_target: int = 500, max_abs: int = 1000) -> dict[int, str]:
    base = {Fraction(x): str(x) for x in palette}
    depth1 = _combine(base, base, max_abs)
    upto1 = dict(base)
    upto1.update(depth1)
    depth2 = _combine(upto1, base, max_abs)
    all_values = dict(upto1)
    all_values.update(depth2)
    return {
        int(value): expr
        for value, expr in all_values.items()
        if value.denominator == 1 and 1 <= value <= max_target
    }


@lru_cache(maxsize=1)
def run() -> dict:
    spec = json.loads(PREREG.read_text(encoding="utf-8"))
    palette = spec["symbolic_palette"]
    lo, hi = spec["target_range"]
    if lo != 1:
        raise ValueError("demo currently requires target range starting at 1")
    max_abs = spec["grammar"]["max_absolute_intermediate"]

    observed = reachable(palette, hi, max_abs)
    focal = spec["focal_targets"]

    null = spec["null_model"]
    rng = random.Random(null["seed"])
    frame_lo, frame_hi = null["sampling_frame"]
    coverages = []
    hit_counts = {str(t): 0 for t in focal}
    both_hits = 0

    for _ in range(null["trials"]):
        sample = sorted(rng.sample(range(frame_lo, frame_hi + 1), null["palette_size"]))
        r = reachable(sample, hi, max_abs)
        coverages.append(len(r))
        flags = []
        for t in focal:
            hit = t in r
            flags.append(hit)
            if hit:
                hit_counts[str(t)] += 1
        if all(flags):
            both_hits += 1

    return {
        "experiment_id": spec["experiment_id"],
        "claim_type": "STATISTICAL",
        "scope": spec["scope"],
        "symbolic_palette": palette,
        "target_range": spec["target_range"],
        "coverage_count": len(observed),
        "coverage_fraction": f"{len(observed)}/{hi}",
        "focal_examples": {str(t): observed.get(t) for t in focal},
        "null": {
            "trials": null["trials"],
            "seed": null["seed"],
            "coverage_mean": sum(coverages) / len(coverages),
            "coverage_min": min(coverages),
            "coverage_max": max(coverages),
            "target_hit_counts": hit_counts,
            "both_hit_count": both_hits,
        },
        "interpretation_rule": spec["interpretation_rule"],
        "does_not_establish": spec["does_not_establish"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
