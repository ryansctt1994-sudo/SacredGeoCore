import tempfile
import unittest
from pathlib import Path

from audits.forge_depguard import scan


def project(files):
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    for name, body in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    return tmp, root


class TestForgeImportClosure(unittest.TestCase):
    def check(self, files, phrase=None):
        tmp, root = project(files)
        try:
            issues = scan(root)
        finally:
            tmp.cleanup()
        if phrase is None:
            self.assertEqual(issues, [])
        else:
            self.assertTrue(any(phrase in issue for issue in issues), issues)

    def test_actual_forge_dependency_closure(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(scan(root), [])

    def test_safe_stdlib_and_firstparty_chain(self):
        self.check({"smc/__init__.py": "", "smc/core.py": "from . import util\n",
                    "smc/util.py": "import fractions\n", "witness/core.py": "import smc.core\n"})

    def test_direct_import(self):
        self.check({"smc/core.py": "import research.bridge\n", "research/bridge.py": ""}, "forbidden import")

    def test_relative_import_alias(self):
        self.check({"smc/__init__.py": "from ..research import bridge as b\n", "research/__init__.py": ""},
                   "relative import escapes")

    def test_transitive_helper_import(self):
        self.check({"witness/core.py": "import helper\n", "helper.py": "import research.lab\n",
                    "research/lab.py": ""}, "forbidden import")

    def test_dynamic_import_alias(self):
        self.check({"smc/core.py": "from importlib import import_module as loader\nloader('re'+'search.lab')"},
                   "dynamic import/execution")

    def test_importlib_util_alias_is_detected(self):
        self.check({"smc/core.py": "import importlib.util\nimportlib.util.spec_from_file_location('x', 'somewhere.py')\n"},
                   "dynamic import/execution")

    def test_dynamic_exec(self):
        self.check({"smc/core.py": "exec('x=1')\n"}, "dynamic import/execution")

    def test_literal_dynamic_reference(self):
        self.check({"smc/core.py": "open('research/bridge/claims.json')\n"}, "forbidden literal")

    def test_assigned_importlib_alias_bypass(self):
        self.check({"smc/core.py": "import importlib\nloader = importlib.import_module\nloader('re'+'search.bridge')\n"},
                   "dynamic module capability")

    def test_getattr_importlib_bypass(self):
        self.check({"smc/core.py": "import importlib\ngetattr(importlib, 'import_' + 'module')('research.bridge')\n"},
                   "reflected module capability")

    def test_sys_modules_bypass(self):
        self.check({"smc/core.py": "import sys\nm = sys.modules\n"},
                   "dynamic module capability")

    def test_witness_import_poisoning_is_allowlisted(self):
        self.check({"witness/__main__.py": "import sys\\nsys.modules['smc'] = None\\n"})

    def test_witness_cannot_set_arbitrary_sys_modules(self):
        self.check({"witness/__main__.py": "import sys\\nsys.modules['research.bridge'] = object()\\n"},
                   "dynamic module capability")

    def test_entrypoint_loader(self):
        self.check({"smc/core.py": "from importlib.metadata import entry_points\nx = entry_points()\n"},
                   "unreviewed import capability")

    def test_pth_startup_hook(self):
        self.check({"smc/core.py": "pass\n", "startup.pth": "import research.bridge\n"},
                   "interpreter startup hook")

    def test_unknown_thirdparty_fails_closed(self):
        self.check({"smc/core.py": "import unreviewed_dependency\n"}, "unreviewed external import")

    def test_negative_controls_prose_and_comments(self):
        self.check({"smc/core.py": "# import research.bridge\nstatement='ordinary research prose'\n"})


if __name__ == "__main__":
    unittest.main()
