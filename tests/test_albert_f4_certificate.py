import copy
import json
import subprocess
import sys
import unittest

from research import check_albert_f4 as checker
from research.lab import albert_f4 as f

GOOD = json.loads(f.CERTIFICATE.read_text(encoding="utf-8"))


class TestCertificate(unittest.TestCase):
    def reject(self, change, why):
        bad = copy.deepcopy(GOOD)
        change(bad)
        with self.assertRaisesRegex(checker.Rejected, why):
            checker.check(bad)

    def test_committed_certificate_regenerates(self):
        self.assertEqual(f.CERTIFICATE.read_text(encoding="utf-8"), f.certificate_text())

    def test_accepted_alone_in_isolated_python(self):
        done = subprocess.run([sys.executable, "-I", checker.__file__], capture_output=True, text=True, timeout=120)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("ACCEPTED", done.stdout)

    def test_checker_shares_no_code_with_the_program(self):
        with open(checker.__file__, encoding="utf-8") as source:
            imports = [line for line in source if line.startswith(("import ", "from "))]
        self.assertEqual(imports, ["import json\n", "import sys\n", "from pathlib import Path\n"])

    def test_another_sign_convention_for_octonions_is_noticed(self):
        # e1 -> -e1 gives octonions again, but the matrices no longer fit them
        def flip(c):
            t = c["octonions"]
            for i in range(8):
                for j in range(8):
                    if ((i == 1) + (j == 1) + (t[i][j][1] == 1)) % 2:
                        t[i][j][0] *= -1
        self.reject(flip, "not a derivation")

    def test_forgeries_are_rejected(self):
        def octonion(c): c["octonions"][1][2][0] *= -1
        def entry(c): c["derivations"][7][0][2] += 1
        def repeated(c): c["derivations"][5] = c["derivations"][6]
        def missing(c): c["derivations"].pop()
        def coefficient(c): c["twice_brackets"][100][2][0][1] += 1
        def dropped(c): c["twice_brackets"].pop(300)
        def truth(c): c["derivations"][0][0][2] = True
        def fraction(c): c["derivations"][0][0][2] = 1.0
        def extra(c): c["verdict"] = "ACCEPTED"
        for change, why in ((octonion, "lengths do not multiply"), (entry, "not a derivation"),
                            (repeated, "not independent"), (missing, "must be 52"), (coefficient, "bracket is wrong"),
                            (dropped, "bracket is wrong"), (truth, "wrong kind"), (fraction, "wrong kind"),
                            (extra, "unexpected fields")):
            with self.subTest(change.__name__):
                self.reject(change, why)

    def test_bad_files_give_a_failing_exit_code(self):
        self.assertEqual(checker.main([str(f.RESULT)]), 1)
        self.assertEqual(checker.main([str(f.RESULT.with_name("no_such_file.json"))]), 1)

    def test_negative_definite(self):
        self.assertTrue(checker.negative_definite([[-2, 1], [1, -2]]))
        for m in ([[-1, 2], [2, -1]], [[2, 0], [0, 2]], [[-1, 1], [1, -1]], [[-2, 1], [0, -2]]):
            self.assertFalse(checker.negative_definite(m))


if __name__ == "__main__":
    unittest.main()
