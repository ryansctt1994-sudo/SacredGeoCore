"""Synthetic mythic-compression / cultural-memory channel.

The purpose is methodological: show how a small subset of salient features can
survive repeated transmission while the total state becomes a poor reconstruction
of the original event.

No historical corpus is used and no real myth is evaluated.
"""
from __future__ import annotations

from fractions import Fraction
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[2]
PREREG = ROOT / "data" / "prereg_mythic_compression.json"


def _event(spec: dict) -> tuple[set[int], set[int]]:
    model = spec["event_model"]
    rng = random.Random(model["event_seed"])
    original = set(rng.sample(range(model["feature_count"]), model["initial_active_features"]))
    salient = {i for i in range(model["feature_count"]) if i % 4 == 0}
    return original, salient


def _transmit(
    original: set[int],
    salient: set[int],
    *,
    feature_count: int,
    generations: int,
    rng: random.Random,
    selected: bool,
) -> set[int]:
    state = set(original)
    for _ in range(generations):
        nxt: set[int] = set()
        for i in range(feature_count):
            if selected:
                loss = 0.02 if i in salient else 0.10
            else:
                loss = 0.08
            gain = 0.03
            if i in state:
                if rng.random() >= loss:
                    nxt.add(i)
            else:
                if rng.random() < gain:
                    nxt.add(i)
        state = nxt
    return state


def _ratio(num: int, den: int) -> Fraction:
    return Fraction(num, den) if den else Fraction(1)


def _metrics(final: set[int], original: set[int], salient: set[int]) -> dict[str, Fraction]:
    """Per-trial metrics as exact rationals (every metric is a ratio of set sizes)."""
    inter = final & original
    union = final | original
    salient_original = original & salient
    return {
        "jaccard": _ratio(len(inter), len(union)),
        "overall_recall": _ratio(len(inter), len(original)),
        "salient_recall": _ratio(len(final & salient_original), len(salient_original)),
        "precision": _ratio(len(inter), len(final)),
    }


def _mean(rows: list[dict[str, Fraction]]) -> dict[str, Fraction]:
    """Exact sample mean. Order-independent and identical on every CPython.

    Do not replace with built-in sum() over floats: CPython 3.12 changed float
    sum() to compensated (Neumaier) summation, so 3.11 and 3.12+ disagree in
    the last bits (see research/audits/py311_mythic_snapshot/).
    """
    keys = rows[0]
    return {k: sum((row[k] for row in rows), Fraction(0)) / len(rows) for k in keys}


def _render(value: Fraction) -> float:
    """Canonical rendering: the unique correctly rounded binary64 of the exact value."""
    return float(value)


def _exact(value: Fraction) -> str:
    return f"{value.numerator}/{value.denominator}"


def run() -> dict:
    spec = json.loads(PREREG.read_text(encoding="utf-8"))
    original, salient = _event(spec)
    t = spec["transmission"]

    out = {}
    for label, selected, seed in (
        ("neutral", False, t["trial_seed_neutral"]),
        ("salience_selected", True, t["trial_seed_selected"]),
    ):
        rng = random.Random(seed)
        rows = []
        for _ in range(t["trials"]):
            final = _transmit(
                original,
                salient,
                feature_count=spec["event_model"]["feature_count"],
                generations=t["generations"],
                rng=rng,
                selected=selected,
            )
            rows.append(_metrics(final, original, salient))
        out[label] = _mean(rows)

    gain = out["salience_selected"]["salient_recall"] - out["neutral"]["salient_recall"]

    return {
        "experiment_id": spec["experiment_id"],
        "claim_type": "STATISTICAL",
        "scope": spec["scope"],
        "original_active_count": len(original),
        "original_salient_active_count": len(original & salient),
        "trials": t["trials"],
        "generations": t["generations"],
        "numeric_invariant": (
            "Metrics are exact rational means over the seeded trials; floats are the "
            "correctly rounded binary64 of the exact value. Exact fields are authoritative."
        ),
        "neutral": {k: _render(v) for k, v in out["neutral"].items()},
        "salience_selected": {k: _render(v) for k, v in out["salience_selected"].items()},
        "salient_recall_gain": _render(gain),
        "exact": {
            "neutral": {k: _exact(v) for k, v in out["neutral"].items()},
            "salience_selected": {k: _exact(v) for k, v in out["salience_selected"].items()},
            "salient_recall_gain": _exact(gain),
        },
        "interpretation_rule": spec["interpretation_rule"],
        "does_not_establish": spec["does_not_establish"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
