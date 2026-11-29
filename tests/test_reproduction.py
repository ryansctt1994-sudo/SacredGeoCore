import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

from smc.kernel import build_all
from smc.reproduce import compare

REPO = Path(__file__).resolve().parent.parent


class TestReproduction(unittest.TestCase):
    def test_witness_never_imports_smc(self):
        for p in (REPO / "witness").rglob("*.py"):
            src = p.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"^\s*(from|import)\s+smc\b", src, re.M), p.name)

    def test_isolated_witness_agrees(self):
        out = subprocess.run([sys.executable, "-E", "-s", "-m", "witness"], cwd=REPO,
                             capture_output=True, text=True, check=True)
        rep = compare(build_all(), json.loads(out.stdout))
        self.assertEqual(rep["summary"]["DISAGREE"], 0)
        self.assertEqual(rep["summary"]["WITNESS_SELF_CHECK_FAILED"], 0)
        self.assertEqual(rep["summary"]["UNWITNESSED"], 0)
        self.assertEqual(rep["summary"]["AGREE"], 9)
        self.assertEqual(rep["R2_independent_party"], "NOT ESTABLISHED")

    def test_disagreement_is_detected(self):
        from witness import core
        orig = core._tables
        try:
            core._tables = lambda: {**orig(), "GADOL": {**orig()["GADOL"], "ץ": 901}}
            rep = compare(build_all(), core.run_all())
        finally:
            core._tables = orig
        verdicts = {r["object_id"]: r["verdict"] for r in rep["objects"]}
        self.assertEqual(verdicts["GEC.HEBREW.SYSTEMS"], "DISAGREE")

    def test_committed_receipts_regenerate(self):
        out = subprocess.run([sys.executable, "-m", "smc", "verify"], cwd=REPO, capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout)


if __name__ == "__main__":
    unittest.main()
