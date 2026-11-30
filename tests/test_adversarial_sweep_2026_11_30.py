"""GROK-RAVEN adversarial tests, sweep 2026-11-30.

These tests are EXPECTED TO FAIL on loom-bridge-v0.1 @ b9db833.  Each one encodes
a weakness found by the sweep; see research/audits/sweep_2026-11-30/README.md.
They do not modify any receipt, snapshot, evidence level or O0 status.

1. round(x, 12) canonicalisation of the mythic means is not reduction-order
   independent.  Under an alternate (equally admissible) preregistration
   -- selected-arm seed 113, 200 trials -- CPython 3.11's left-to-right sum()
   and CPython 3.12+'s compensated sum() give different canonical values.
   The test emulates both reductions in ONE interpreter, so it fails
   identically on 3.11, 3.12 and 3.13.

2. The LOOM->FORGE import firewall in tests/test_loom_bridge.py is a substring
   scan for three markers.  Ordinary import spellings evade it.
"""
import ast
import json
import math
import random
import unittest

from research.lab import mythic_compression_demo as m


def _left_fold(xs):
    s = 0.0
    for x in xs:
        s += x
    return s


def _neumaier(xs):
    """CPython >= 3.12 float path of builtin sum() (Neumaier compensation)."""
    s = 0.0
    c = 0.0
    for x in xs:
        t = s + x
        c += (s - t) + x if abs(s) >= abs(x) else (x - t) + s
        s = t
    return s + c if c and math.isfinite(c) else s


class TestEmulationIsFaithful(unittest.TestCase):
    """Negative control for test 1: the emulations reproduce the two real sum()s."""

    def test_emulations_match_reference_vectors(self):
        self.assertEqual(_left_fold([0.1] * 10), 0.9999999999999999)  # CPython 3.11 sum()
        self.assertEqual(_neumaier([0.1] * 10), 1.0)  # CPython 3.12+ sum()
        r = random.Random(1)
        xs = [r.random() / 7 for _ in range(1000)]
        import sys
        ref = _neumaier if sys.version_info >= (3, 12) else _left_fold
        self.assertEqual(sum(xs), ref(xs))


class TestMythicCanonicalisationIsOrderIndependent(unittest.TestCase):
    SEED, TRIALS = 113, 200  # found by research/audits/sweep_2026-11-30/round12_seed_sweep.py

    def test_round12_survives_alternate_preregistration(self):
        spec = json.loads(m.PREREG.read_text(encoding="utf-8"))
        original, salient = m._event(spec)
        rng = random.Random(self.SEED)
        rows = [
            m._metrics(
                m._transmit(original, salient,
                            feature_count=spec["event_model"]["feature_count"],
                            generations=spec["transmission"]["generations"],
                            rng=rng, selected=True),
                original, salient)
            for _ in range(self.TRIALS)
        ]
        for key in rows[0]:
            xs = [row[key] for row in rows]
            with self.subTest(field=key):
                py311 = m._canon_float(_left_fold(xs) / len(xs))
                py312 = m._canon_float(_neumaier(xs) / len(xs))
                self.assertEqual(py311, py312,
                                 "canonical snapshot value depends on CPython's sum() algorithm")


class TestForgeFirewallScanStrength(unittest.TestCase):
    """The existing scan (tests/test_loom_bridge.py:54-60) uses these markers."""

    EXISTING_MARKERS = ("import research.bridge", "from research.bridge", "docs.loom")
    EVASIONS = (
        "from research import bridge",
        "import research.lab.mythic_compression_demo",               # LAB -> FORGE
        "import importlib; importlib.import_module('research.bridge')",
        "from research.lab import numeric_symbolism_demo",          # LAB -> FORGE
        "import research.historical",
        "open('research/bridge/claims.json')",
    )

    @staticmethod
    def _ast_reaches_research(src: str) -> bool:
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import) and any(a.name.split(".")[0] == "research" for a in node.names):
                return True
            if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "research":
                return True
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.startswith("research"):
                return True
        return False

    def test_negative_control_stronger_check_catches_every_evasion(self):
        for src in self.EVASIONS:
            with self.subTest(src=src):
                self.assertTrue(self._ast_reaches_research(src))

    def test_existing_marker_scan_catches_every_evasion(self):
        missed = [src for src in self.EVASIONS
                  if not any(marker in src for marker in self.EXISTING_MARKERS)]
        self.assertEqual(missed, [], "substring firewall scan misses these LOOM/LAB->FORGE paths")


if __name__ == "__main__":
    unittest.main()
