"""Every research program must signal failure and save nothing when its own conditions do not hold."""
import contextlib
import copy
import importlib
import io
import json
import unittest
from pathlib import Path
from unittest.mock import patch

LAB = Path(__file__).resolve().parents[1] / "research" / "lab"


def spoil(*path, value):
    def change(doc):
        for key in path[:-1]:
            doc = doc[key]
        doc[path[-1]] = value
    return change


VERDICT = [spoil("status", value="FAIL")]
SPOILED = {
    "e8_rigid": VERDICT,
    "explorations": VERDICT, "flower_dimensions": VERDICT, "icosahedron_e8": VERDICT, "metatron_cube": VERDICT,
    "sriyantra": VERDICT, "sriyantra_unique": VERDICT,
    "sound_and_line": [spoil("lines", "sri_yantra", "loops_needed", value=2),
                       spoil("sound", "smallest_d_with_major_chord_4_5_6", value=6)],
    "vision": [spoil("simulation", "rows", 3, "islands", value=[5, 5, 5, 5]),
               spoil("swelling_flower", "spirals", 0, "worst error", value="FAILED")],
    "squares": [spoil("two_spacings", "rows", 2, "grown", value=[70]),
                spoil("four_quarters", "rows", 1, "common", value=[.5])],
    "mercurius": [spoil("dimensions", "19-point Flower", "from each point", value={"14": 1}),
                  spoil("wave memory, 37 points", "Flower", "noise 0.1", "mean", value=11.0),
                  spoil("dreams", "at the chosen number, seeds 11-30", "weaken",
                        value={"seeds better": 19, "seeds worse": 1})],
    "roles": [spoil("guesses", "3. competition gives more individuality", "holds", value=True),
              spoil("guesses", "6. competition tells events apart better", "holds", value=False),
              spoil("perfect symmetry, no noise: different weights at the end", "learning", "no nudge", value={"7": 20}),
              spoil("added afterwards, perfect Flower, worlds 21-40",
                    "learning and competition: worlds more individual when hearing the same place", value=19)],
    "albert_f4": [spoil("derivations", "independent ones found", value=51), spoil("derivations", "at most", value=53),
                  spoil("derivations", "all of them obey the product rule", value=False),
                  spoil("killing form", "negative pivots", value=51),
                  spoil("commuting with one element, at most", value=5)],
}


class TestFailClosed(unittest.TestCase):
    def call(self, module, doc, argv):
        """(exit code, number of files written, error text) of main() when run() returns doc."""
        errors = io.StringIO()
        with patch.object(module, "run", return_value=doc), patch.object(Path, "write_text") as write, \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(errors):
            code = module.main(argv)
        return code, write.call_count, errors.getvalue()

    def test_every_program_with_a_result_is_covered(self):
        found = {p.stem for p in LAB.glob("*.py") if "RESULT.write_text(" in p.read_text(encoding="utf-8")}
        self.assertEqual(found, set(SPOILED))

    def test_good_results_pass_and_spoiled_ones_do_not(self):
        for name, changes in SPOILED.items():
            module = importlib.import_module("research.lab." + name)
            good = json.loads(module.RESULT.read_text(encoding="utf-8"))
            self.assertEqual(self.call(module, good, []), (0, 0, ""), name)
            for change in changes:
                bad = copy.deepcopy(good)
                change(bad)
                for argv in ([], ["--write"]):
                    code, written, errors = self.call(module, bad, argv)
                    self.assertEqual((code, written), (1, 0), name)
                    self.assertIn("FAILED:", errors)


if __name__ == "__main__":
    unittest.main()
