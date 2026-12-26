import copy
import json
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from audits.strict_v1 import (
    firewall_problems, is_square_in_quadratic, receipt_problems, scan, source_problems,
)
from smc.firewall import Claim, ClaimType as T, Evidence, EvidenceKind as K, audit
from smc.receipts import sha256, verify_receipt

ROOT = Path(__file__).resolve().parents[1]


def reseal(receipt):
    receipt.pop("receipt_digest", None)
    receipt["receipt_digest"] = sha256(receipt)
    return receipt


class TestStrictReceipts(unittest.TestCase):
    def setUp(self):
        self.receipt = json.loads((ROOT / "receipts/SGC.VESICA.json").read_text(encoding="utf-8"))

    def test_repository_passes(self):
        self.assertEqual(scan(ROOT), [])

    def test_truthy_string_passes_v01_but_not_strict(self):
        r = copy.deepcopy(self.receipt)
        r["checks"][0]["passed"] = "false"
        reseal(r)
        self.assertEqual(verify_receipt(r), [])
        self.assertIn("checks[0].passed is not a boolean", receipt_problems(r))

    def test_resealed_policy_violations_rejected(self):
        def promote(r): r["governance"]["authority"] = "O1"
        def evidentiary(r): r["loom"] = [{"evidentiary": True}]
        def refused(r): r["claim"]["firewall"]["accepted"] = False
        def duplicate(r): r["checks"].append(copy.deepcopy(r["checks"][0]))
        def empty(r): r["checks"] = []
        for mutate in (promote, evidentiary, refused, duplicate, empty):
            with self.subTest(mutate=mutate.__name__):
                r = copy.deepcopy(self.receipt)
                mutate(r)
                self.assertTrue(receipt_problems(reseal(r)))

    def test_malformed_and_tampered_input_reported_not_raised(self):
        for bad in (None, [], {}, {"checks": [None]}, {**self.receipt, "invariants": {"x": 1.5}}):
            with self.subTest(bad=str(bad)[:40]):
                self.assertTrue(receipt_problems(bad))
        r = copy.deepcopy(self.receipt)
        r["invariants"]["height_squared_unit_radius"]["rational"] = "4"
        self.assertIn("invariants_digest mismatch", receipt_problems(r))


class TestStrictFirewall(unittest.TestCase):
    def test_speculation_cannot_assert_proof_directly_or_upstream(self):
        guess = Claim("g", T.SPECULATIVE, "proved!", (), (), True)
        self.assertTrue(audit(guess).accepted)  # the v0.1 gap
        self.assertTrue(firewall_problems(guess))
        reading = Claim("r", T.SYMBOLIC, "a reading", (), (guess,))
        self.assertTrue(firewall_problems(reading))

    def test_plain_speculation_and_warranted_math_still_accepted(self):
        self.assertEqual(firewall_problems(Claim("s", T.SPECULATIVE, "maybe")), [])
        self.assertEqual(firewall_problems(
            Claim("m", T.MATH, "x", (Evidence(K.EXHAUSTIVE_COMPUTATION, "-"),))), [])


class TestQuadraticSquares(unittest.TestCase):
    def test_every_small_square_is_recognised(self):
        qs = [Fraction(n, m) for n in range(-4, 5) for m in (1, 2, 3)]
        for d in (3, 5):
            for x in qs:
                for y in qs:
                    self.assertTrue(is_square_in_quadratic(x * x + d * y * y, 2 * x * y, d))

    def test_nonsquares(self):
        self.assertTrue(is_square_in_quadratic(6, 2, 5))    # (1 + sqrt5)^2
        self.assertFalse(is_square_in_quadratic(10, 2, 5))  # the pentagram radicand
        self.assertFalse(is_square_in_quadratic(2, 0, 5))
        self.assertFalse(is_square_in_quadratic(-1, 0, 5))
        with self.assertRaises(ValueError):
            is_square_in_quadratic(1, 1, 4)


class TestStrictSources(unittest.TestCase):
    def test_bypasses_of_the_v01_lint_are_rejected(self):
        for src in ("import builtins\nbuiltins.exec('1')\n", "from sys import modules\n",
                    "from builtins import eval as e\n", "open('research/x.json')\n",
                    "import subprocess\n", "import _frozen_importlib\n", "f = exec\n",
                    "from pathlib import Path\nPath('x').read_text()\n",
                    "import json\njson.__dict__\n", "def broken(:\n"):
            with self.subTest(src=src), tempfile.TemporaryDirectory() as td:
                (Path(td) / "smc").mkdir()
                (Path(td) / "smc/kernel_helper.py").write_text(src, encoding="utf-8")
                self.assertTrue(source_problems(Path(td)))

    def test_cli_may_not_reach_the_module_registry(self):
        for src in ("import sys\nsys.modules\n", "import sys as s\ns.modules\n"):
            with self.subTest(src=src), tempfile.TemporaryDirectory() as td:
                (Path(td) / "smc").mkdir()
                (Path(td) / "smc/__main__.py").write_text(src, encoding="utf-8")
                self.assertTrue(source_problems(Path(td)))


if __name__ == "__main__":
    unittest.main()
