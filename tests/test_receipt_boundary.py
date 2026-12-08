"""Adversarial regression tests for the static v0.1 receipt producer boundary."""
import tempfile
import unittest
from pathlib import Path

from audits.receipt_boundary import DECLARED_INPUTS, scan


def project(sources):
    temporary = tempfile.TemporaryDirectory()
    root = Path(temporary.name)
    defaults = {
        "smc/kernel.py": "from . import data\n",
        "smc/data.py": "from pathlib import Path\n" + "\n".join(
            repr(Path(p).name) for p in sorted(DECLARED_INPUTS))
    }
    defaults.update({p: "fixture" for p in DECLARED_INPUTS})
    defaults.update(sources)
    for name, content in defaults.items():
        path = root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(content, encoding="utf-8")
    return temporary, root


class TestReceiptProducerBoundary(unittest.TestCase):
    def check(self, files, error=None):
        t, root = project(files)
        try:
            errors = scan(root)
        finally:
            t.cleanup()
        if error is None:
            self.assertEqual(errors, [])
        else:
            self.assertTrue(any(error in item for item in errors), errors)

    def test_safe_stdlib_and_smc_imports(self):
        self.check({"smc/__init__.py": "", "smc/geometry/__init__.py": "",
                    "smc/kernel.py": "import math\nfrom . import data\nfrom .geometry import shapes\n"})

    def test_reject_missing_fingerprinted_smc_module(self):
        self.check({"smc/kernel.py": "import smc.fake_helper\n"},
                   "missing protected module")

    def test_reject_external_project_dependency(self):
        self.check({"smc/kernel.py": "import candidate_evidence.typed_evidence\n"},
                   "unfingerprinted Python dependency")

    def test_reject_research_alias(self):
        self.check({"smc/kernel.py": "from research.bridge import claim as c\n"},
                   "unfingerprinted Python dependency")

    def test_reject_unreviewed_thirdparty(self):
        self.check({"smc/kernel.py": "import numpy\n"}, "unfingerprinted Python dependency")

    def test_reject_dynamic_import(self):
        self.check({"smc/kernel.py": "import importlib as loader\n"}, "dynamic-loader module disallowed")

    def test_reject_dynamic_exec(self):
        self.check({"smc/kernel.py": "exec('hello')\n"}, "dynamic code operation disallowed")

    def test_reject_sys_modules(self):
        self.check({"smc/kernel.py": "import sys\nfound = sys.modules\n"},
                   "dynamic module registry access disallowed")

    def test_reject_new_literal_data_dependency(self):
        self.check({"smc/data.py": "from pathlib import Path\n'extra.json'\n"},
                   "literal input set differs")

    def test_reject_startup_hook(self):
        self.check({"bootstrap.pth": "import research.bridge\n"}, "startup hook disallowed")

    def test_actual_repository_boundary(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(scan(root), [])


if __name__ == "__main__":
    unittest.main()
