"""Synthetic mythic-compression / cultural-memory channel.

The purpose is methodological: show how a small subset of salient features can
survive repeated transmission while the total state becomes a poor reconstruction
of the original event.

No historical corpus is used and no real myth is evaluated.
"""
from __future__ import annotations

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


def _metrics(final: set[int], original: set[int], salient: set[int]) -> dict[str, float]:
    inter = final & original
    union = final | original
    salient_original = original & salient
    return {
        "jaccard": len(inter) / len(union) if union else 1.0,
        "overall_recall": len(inter) / len(original) if original else 1.0,
        "salient_recall": len(final & salient_original) / len(salient_original) if salient_original else 1.0,
        "precision": len(inter) / len(final) if final else 1.0,
    }


def _canon_float(value: float) -> float:
    """Canonical research-metric precision for cross-runtime snapshots."""
    return round(value, 12)


def _mean(rows: list[dict[str, float]]) -> dict[str, float]:
    keys = rows[0]
    return {k: _canon_float(sum(row[k] for row in rows) / len(rows)) for k in keys}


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

    return {
        "experiment_id": spec["experiment_id"],
        "claim_type": "STATISTICAL",
        "scope": spec["scope"],
        "original_active_count": len(original),
        "original_salient_active_count": len(original & salient),
        "trials": t["trials"],
        "generations": t["generations"],
        "neutral": out["neutral"],
        "salience_selected": out["salience_selected"],
        "salient_recall_gain": _canon_float(
            out["salience_selected"]["salient_recall"] - out["neutral"]["salient_recall"]
        ),
        "interpretation_rule": spec["interpretation_rule"],
        "does_not_establish": spec["does_not_establish"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
