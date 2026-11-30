"""Numeric invariant for the mythic-compression snapshot (GROK-RAVEN audit).

Background: on CPython 3.11 the snapshot differed from 3.12/3.13 in the last
bits of four float fields because built-in sum() over floats changed in 3.12
(compensated summation). The fix computes exact rational means; these tests pin
the invariant that makes the snapshot runtime-independent *without* tolerance.
"""
import json
import random
import unittest
from fractions import Fraction
from pathlib import Path

from research.lab import mythic_compression_demo as m

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "research" / "results" / "mythic_compression_v0.1.json"
CHANNELS = ("neutral", "salience_selected")


def _rows(selected: bool, seed: int, trials=None):
    spec = json.loads(m.PREREG.read_text(encoding="utf-8"))
    original, salient = m._event(spec)
    t = spec["transmission"]
    rng = random.Random(seed)
    return [m._metrics(m._transmit(original, salient, feature_count=spec["event_model"]["feature_count"],
                                   generations=t["generations"], rng=rng, selected=selected),
                       original, salient)
            for _ in range(t["trials"] if trials is None else trials)]


class TestMythicNumericInvariant(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = m.run()
        cls.snap = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        t = json.loads(m.PREREG.read_text(encoding="utf-8"))["transmission"]
        cls.rows = _rows(False, t["trial_seed_neutral"])

    def test_per_trial_metrics_are_exact_rationals(self):
        for row in self.rows:
            for v in row.values():
                self.assertIsInstance(v, Fraction)

    def test_float_fields_are_correctly_rounded_exact_values(self):
        for ch in CHANNELS:
            for k, s in self.snap["exact"][ch].items():
                self.assertEqual(self.snap[ch][k], float(Fraction(s)), (ch, k))
        self.assertEqual(self.snap["salient_recall_gain"],
                         float(Fraction(self.snap["exact"]["salient_recall_gain"])))

    def test_exact_gain_is_difference_of_exact_recalls(self):
        ex = self.snap["exact"]
        self.assertEqual(Fraction(ex["salient_recall_gain"]),
                         Fraction(ex["salience_selected"]["salient_recall"])
                         - Fraction(ex["neutral"]["salient_recall"]))

    def test_reduction_is_order_independent(self):
        # Exact means cannot depend on summation order or algorithm.
        rev = list(reversed(self.rows))
        shuf = list(self.rows)
        random.Random(0).shuffle(shuf)
        base = m._mean(self.rows)
        self.assertEqual(m._mean(rev), base)
        self.assertEqual(m._mean(shuf), base)

    def test_seed_113_counterexample_exact_reduction(self):
        rows = _rows(True, 113, 200)
        base = m._mean(rows)
        self.assertEqual(base, m._mean(list(reversed(rows))))
        for key in base:
            self.assertIsInstance(base[key], Fraction)
            self.assertEqual(base[key], sum((r[key] for r in rows), Fraction(0))/200)
        # The old pipeline must still exhibit the recorded counterexample.
        floats = [float(r["precision"]) for r in rows]
        naive = 0.0
        for x in floats:
            naive += x
        import math
        self.assertEqual(round(naive/200, 12), 0.551474887488)
        self.assertEqual(round(math.fsum(floats)/200, 12), 0.551474887489)

    def test_negative_control_float_reduction_is_order_sensitive(self):
        # The hazard is real: plain left-to-right float addition of the same
        # rows depends on order. If this ever stops failing, the control is stale.
        floats = [float(r["precision"]) for r in self.rows]

        def naive(xs):
            acc = 0.0
            for x in xs:
                acc += x
            return acc

        sums = {naive(floats), naive(list(reversed(floats))), naive(sorted(floats))}
        self.assertGreater(len(sums), 1)

    def test_preregistered_hypothesis_holds_exactly(self):
        ex = self.snap["exact"]
        self.assertGreater(Fraction(ex["salience_selected"]["salient_recall"]),
                           Fraction(ex["neutral"]["salient_recall"]))

    def test_no_rounding_tolerance_in_snapshot_path(self):
        src = Path(m.__file__).read_text(encoding="utf-8")
        self.assertNotIn("round(", src)


if __name__ == "__main__":
    unittest.main()
