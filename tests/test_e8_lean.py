"""Tests around the Lean proofs.  Lean itself runs in its own GitHub workflow (lean-e8.yml).

Lean checks that the proof follows from the definitions.  These tests check, without Lean, that the
definitions describe E8, and that the checking script cannot pass by mistake.
"""
import contextlib
import io
import re
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from research.lean import check

TEXT = (check.FOLDER / "E8Cut.lean").read_text(encoding="utf-8")
WAVES = (check.FOLDER / "Waves.lean").read_text(encoding="utf-8")
STEPS = [tuple(int(i == j) for j in range(8)) for i in range(8)]


def lean_dot():
    """The inner product, read from the Lean file."""
    body = re.search(r"def dot \(x y : Pt\) : Int :=\n(.*?)\n\n", TEXT, re.S)[1]
    body = re.sub(r"([xy])\.x(\d)", lambda m: f"{m[1]}[{int(m[2]) - 1}]", body)
    if re.sub(r"[xy]\[[0-7]\]|[-+*()\s2]", "", body):
        raise AssertionError("unexpected text in the Lean definition of dot")
    return eval(f"lambda x, y: ({body})")


def determinant(matrix):
    rows, value = [[Fraction(v) for v in row] for row in matrix], Fraction(1)
    for i in range(len(rows)):
        pivot = next((r for r in range(i, len(rows)) if rows[r][i]), None)
        if pivot is None:
            return 0
        if pivot != i:
            rows[i], rows[pivot], value = rows[pivot], rows[i], -value
        value *= rows[i][i]
        for r in range(i + 1, len(rows)):
            factor = rows[r][i] / rows[i][i]
            rows[r] = [a - factor * b for a, b in zip(rows[r], rows[i])]
    return value


def neighbours(dot):
    found, todo = set(STEPS), list(STEPS)
    while todo:
        e = todo.pop()
        for s in STEPS:
            reflected = tuple(a - dot(e, s) * b for a, b in zip(e, s))
            if reflected not in found:
                found.add(reflected)
                todo.append(reflected)
    return found


def good_cuts(steps, size):
    """All non-zero numberings for which every step in the list jumps at most one layer."""
    level = [()]
    for k in range(size):
        ready = [e for e in steps if e[k] and not any(e[k + 1:])]
        level = [cut for start in level for v in (-1, 0, 1) for cut in [start + (v,)]
                 if all(abs(sum(a * b for a, b in zip(cut, e))) <= 1 for e in ready)]
    return [cut for cut in level if any(cut)]


class TestLeanDefinitions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dot = staticmethod(lean_dot())
        cls.steps = neighbours(cls.dot)

    def test_the_lean_lattice_is_e8(self):
        gram = [[self.dot(a, b) for b in STEPS] for a in STEPS]
        self.assertEqual(gram, [list(column) for column in zip(*gram)])
        self.assertEqual([gram[i][i] for i in range(8)], [2] * 8)
        self.assertEqual(determinant(gram), 1)
        self.assertEqual(len(self.steps), 240)
        self.assertTrue(all(self.dot(e, e) == 2 for e in self.steps))

    def test_direct_search_agrees_with_the_lean_results(self):
        self.assertEqual(good_cuts(self.steps, 8), [])
        e7 = good_cuts([e for e in self.steps if e[7] == 0], 7)
        self.assertEqual(len(e7), 56)
        self.assertIn((0, 0, 0, 0, 0, 0, 1), e7)

    def test_statements_are_the_ones_described(self):
        for statement in (
            "def Step (e : Pt) : Prop := dot e e = 2\n",
            "def Cut (f : Pt → Int) : Prop := ∀ x y, f (x + y) = f x + f y\n",
            "def Good (f : Pt → Int) : Prop := ∀ x e, Step e → -1 ≤ f (x + e) - f x ∧ f (x + e) - f x ≤ 1\n",
            "theorem no_good_cut {f : Pt → Int} (hf : Cut f) (good : Good f) : ∀ x, f x = 0 := by\n",
            "theorem every_cut_has_a_bolt {f : Pt → Int} (hf : Cut f) {x : Pt} (hx : f x ≠ 0) :\n"
            "    ∃ e, Step e ∧ 2 ≤ f e := by\n",
        ):
            self.assertEqual(TEXT.count(statement), 1, statement)

    def test_wave_statements_are_the_ones_described(self):
        for statement in (
            "variable {K : Type} [Field K] [IsCharP K 0]\n",
            "def Step (e : P) : Prop := dot e e = 2\n",
            "def Additive (U : P → K) : Prop := ∀ x y, U (x + y) = U x + U y\n",
            "  mult : ∀ x y, χ (x + y) = χ x * χ y\n  one : χ zero = 1\n  addU : Additive U\n  addV : Additive V\n"
            "  motion : ∀ c e, Step e → χ (c + e) * U e = χ c * V e + χ c * r\n\n",
            "def Cut (f : P → Int) : Prop := ∀ x y, f (x + y) = f x + f y\n",
            "def Good (f : P → Int) : Prop := ∀ e, Step e → -1 ≤ f e ∧ f e ≤ 1\n",
            "def alternate (f : P → Int) (x : P) : K := if f x % 2 = 0 then 1 else -1\n",
            "theorem Wave.shift_or_slide {χ U V : P → K} {r : K} (w : Wave χ U V r) :\n    r = 0 ∧\n"
            "    (((∀ x, V x = U x) ∧ ((∀ x, U x = 0) ∨ ∀ x, χ x = 1)) ∨\n"
            "     ∃ (f : P → Int) (s : K), Cut f ∧ Good f ∧ s ≠ 0 ∧ (∃ e, Step e ∧ f e ≠ 0) ∧\n"
            "       (∀ x, U x = s * (f x : K)) ∧ (∀ x, V x = -(s * (f x : K))) ∧ ∀ x, χ x = alternate f x) := by\n",
            "theorem e8_only_shifts {χ U V : E8.Pt → K} {r : K} (w : Wave χ U V r) :\n"
            "    r = 0 ∧ (∀ x, V x = U x) ∧ ((∀ x, U x = 0) ∨ ∀ x, χ x = 1) := by\n",
        ):
            self.assertEqual(WAVES.count(statement), 1, statement)


class TestCheckFailsClosed(unittest.TestCase):
    def test_problems(self):
        for results in check.FILES.values():
            lines = check.expected(results)
            good = "\n".join(lines) + "\n"
            self.assertEqual(check.problems(0, good, results), [])
            gap = good.replace("[propext, Classical", "[propext, sorryAx, Classical", 1)
            extra = "x.lean:1:1: warning: declaration uses `sorry`\n" + good
            for code, output in ((1, good), (0, ""), (0, gap), (0, extra), (0, good + "x\n"),
                                 (0, "\n".join(lines[:-1]))):
                with self.subTest(code=code, output=output[:60]):
                    self.assertTrue(check.problems(code, output, results))

    def fake(self, folder, name, text):
        path = Path(folder) / "bin" / name
        path.parent.mkdir(exist_ok=True)
        path.write_text("#!/bin/sh\n" + text, encoding="utf-8")
        path.chmod(0o755)

    def fake_lean(self, folder, skip=None):
        """A pretend Lean that prints the expected lines, except for the file named in skip."""
        text = '[ "$1" = --version ] && exit 0\ncase "$3" in\n'
        for name, results in check.FILES.items():
            lines = [] if name == skip else check.expected(results)
            text += f"*/{name}.lean)\n" + "".join(f'echo "{line}"\n' for line in lines) + ";;\n"
        self.fake(folder, "lean", text + "esac\n")

    def run_main(self, *arguments):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = check.main(list(arguments))
        return code, out.getvalue().count("PASS")

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as folder:
            both, cut = ("--toolchain", folder), ("--toolchain", folder, "--cut-only")
            self.assertEqual(self.run_main(*both), (1, 0))
            self.fake_lean(folder)
            self.assertEqual(self.run_main(*both), (0, 2))
            self.assertEqual(self.run_main(*cut), (0, 1))
            self.assertEqual(self.run_main(*both, "--second-checker"), (1, 0))
            self.fake(folder, "leanexport", "exit 0\n")
            self.fake(folder, "nanoda_bin", 'echo "Checked 0 declarations with no errors"\n')
            self.assertEqual(self.run_main(*both, "--second-checker"), (1, 0))
            self.fake_lean(folder, skip="Waves")
            self.assertEqual(self.run_main(*both), (1, 0))
            self.assertEqual(self.run_main(*cut), (0, 1))
            self.fake_lean(folder, skip="E8Cut")
            self.assertEqual(self.run_main(*cut), (1, 0))


if __name__ == "__main__":
    unittest.main()
