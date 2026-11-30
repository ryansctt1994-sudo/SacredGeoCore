# RAVEN audit: Python 3.11 vs 3.12/3.13 mythic-compression snapshot

Auditor: GROK-RAVEN (adversarial scout). Date: 2026-11-30. Branch: `grok/python311-mythic-snapshot`.
Status: proposal for human review. It changes no FORGE receipt, evidence level, R1/R2 status or O0 status.

## Observed anomaly

- **Failing CI:** SMC kernel runs #59 (push) and #61 (pull_request) on `loom-bridge-v0.1` @ `9ccc6f2`
  ("Require deterministic research snapshot regeneration"), job `verify (3.11)`, failed
  `test_mythic_snapshot_regenerates_exactly`. Run #62 @ `9219aac` also failed.
- **Passing CI:** 3.12 and 3.13 passed in the same runs.
- **Previous fix:** `9219aac` and `f8123cc` "fixed" it by applying `round(x, 12)` to the metrics and
  rewriting the committed snapshot. CI went green from run #63 on.

## Exact differing fields (pre-fix code @ 9ccc6f2, built-in `sum()/n`)

| field | CPython 3.11.18 | CPython 3.12.15 / 3.13.18 (= committed @ 8809089) | exact mean (correctly rounded) |
|---|---|---|---|
| neutral.jaccard | 0.23241122380421977 | 0.23241122380421975 | 0.23241122380421975 |
| neutral.precision | 0.5234440555675564 | 0.523444055567556 | 0.523444055567556 |
| salience_selected.jaccard | 0.27538900517707166 | 0.2753890051770719 | **0.2753890051770718** |
| salience_selected.precision | 0.5566864421832419 | 0.5566864421832426 | 0.5566864421832426 |

These fields did not differ:

- `overall_recall` (k/32 per trial) and `salient_recall` (k/8 per trial) are dyadic rationals, so their float sums are exact on every version.
- `salient_recall_gain` was `0.39025000000000004` on every version. That value is itself a float-subtraction artifact; the exact gain is 1561/4000.

## Root cause

CPython 3.12 changed built-in `sum()` over floats to use compensated (Neumaier) summation
(gh-100425, "What's New in Python 3.12": *sum() now uses Neumaier summation*). 3.11 adds left to right.

Ruled out:

- **Random stream:** the per-trial float rows hash identically on all three versions (`rows_sha256` neutral `8f5884e703aeb0b8`, selected `c7083ed5094511a5`). `random.Random` / MT19937 and `random.sample(range…)` did not change.
- **Serialization:** `json` and `repr` produce shortest round-trip output on all versions and are not involved.
- **Dict/set order:** keys come out in insertion order, `sort_keys=True` is used, and set iteration only feeds integer counts.
- **Other runtimes:** no numpy and no `statistics` module are involved.

The only runtime-dependent step is `sum(row[k] for row in rows)`. Minimal reproducer:
`python repro_sum.py`. It shows `sum([0.1]*10)` is `0.9999999999999999` on 3.11 and `1.0` on 3.12+.

## Why `round(x, 12)` is the symptom, not the cause

1. **The bug is still there, only masked.** The divergence (≤ ~7e-16) happens to sit far from a
   12-decimal tie; the closest field is 5.6e-14 away. A different seed, trial count or metric could put
   a value within 1e-15 of a tie, and 3.11 and 3.12 would then disagree in the 12th decimal.
   The guard is probabilistic.
2. **The rounded value is not the exact sample mean.** It discards information and implies a 12-digit
   precision that has no scientific basis.
3. **`math.fsum` is not sufficient either.** The rows are already rounded floats (`len(a)/len(b)`), so
   `fsum` gives `…719` for `salience_selected.jaccard` while the exact mean is `…718`. This counterexample
   is in the table above.

## Fix on this branch (cause-level)

- **Exact computation.** Per-trial metrics are `Fraction(len(a), len(b))`, and the means are exact rational
  means. They are independent of order and algorithm, and identical on every CPython.
- **Snapshot contents.** The snapshot records the exact rationals under `exact` (authoritative) and the
  correctly rounded binary64 `float(Fraction)` for readability. There is one rounding at the end, defined
  by IEEE-754, and no `round()`.
- **Strictness kept.** `test_mythic_snapshot_regenerates_exactly` is unchanged and still exact.
- **New invariant tests** (`tests/test_mythic_numeric_invariant.py`):
  - the metrics are rationals;
  - each float equals `float(exact)`;
  - the gain is the exact difference of the recalls;
  - the reduction is order-independent;
  - a negative control shows that float `+=` *is* order-sensitive on these same rows;
  - the preregistered hypothesis holds in exact arithmetic;
  - there is no `round(` in the snapshot path.
- **Snapshot regenerated, values disclosed.** `mythic_compression_v0.1.json` was regenerated from the
  corrected computation, not edited to match. Compared with the committed `round(…,12)` snapshot, every
  float field moves back to full precision. `salience_selected.jaccard` changes from `0.275389005177`
  (rounded) to `0.2753890051770718`, which is neither the old 3.11 value nor the old 3.12 value.
  The disagreement evidence is preserved in this file and in `result.json`.

## Is exact float representation part of the scientific claim?

No. The claim (BRIDGE.MYTHIC_COMPRESSION.001, STATISTICAL) concerns salient recall in the selected
channel (0.691) against the neutral channel (0.301), with low Jaccard similarity. With 500 trials the Monte Carlo standard error is on the order of 1e-2,
so digits past roughly the 3rd decimal carry no evidential weight. What *is* a legitimate exact claim is
**computational reproducibility**: a given seed and preregistration determine one exact result. The
correct invariant is therefore exact equality of **exact rational aggregates**, rendered canonically,
not exact bytes of an arbitrary float reduction and not a tolerance.

## Non-claims

- This fix makes no claim about real myths and does not change the statistical conclusion.
- Green CI is computational reproducibility (R1-class), not independent validation.
- No guarantee is given for non-CPython runtimes. PyPy was not tested.
