import ast
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLAIMS = ROOT / "research" / "bridge" / "claims.json"
REPRO = ROOT / "receipts" / "REPRODUCTION.json"

INTERPRETIVE_TYPES = {"SYMBOLIC", "PHILOSOPHICAL", "THEOLOGICAL", "SPECULATIVE"}
PROHIBITED_FIELDS = {
    "proof",
    "formal_proof",
    "empirical_result",
    "physical_truth",
    "authorization_grant",
    "execution_authority",
}


def forbidden_research_references(source, module):
    """Conservative static check, not a sandbox or dynamic noninterference proof.

    Reject named research/LOOM imports and literal module/path references,
    including relative imports that escape the package.
    """
    from importlib.util import resolve_name
    def forbidden(name):
        normalized = name.replace("\\", "/").replace("/", ".").strip(".")
        parts = normalized.split(".")
        return ("research" in parts or "loom" in parts
                or any(p.startswith("loom_") for p in parts))
    issues = []
    for node in ast.walk(ast.parse(source)):
        names = []
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                try:
                    base = resolve_name("." * node.level + base, module)
                except ImportError:
                    issues.append((node.lineno, "relative import escapes package"))
                    continue
            names = [base] + [base + "." + a.name for a in node.names]
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            # Literal module names and paths, including common dynamic
            # import/file-access spellings; avoid matching ordinary prose.
            value = node.value
            if ('.' in value or '/' in value or '\\' in value) and not any(ch.isspace() for ch in value):
                names = [value]
        for name in names:
            if forbidden(name):
                issues.append((node.lineno, name))
    return issues


class TestLoomBridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(CLAIMS.read_text(encoding="utf-8"))
        cls.repro = json.loads(REPRO.read_text(encoding="utf-8"))
        cls.forge_ids = {row["object_id"] for row in cls.repro["objects"]}

    def test_register_is_explicitly_non_evidentiary(self):
        self.assertEqual(self.doc["schema_version"], "LOOM-BRIDGE/0.1")
        self.assertFalse(self.doc["evidentiary"])
        self.assertEqual(self.doc["authority"], "O0")

    def test_every_claim_is_interpretive_and_non_evidentiary(self):
        for claim in self.doc["claims"]:
            with self.subTest(claim=claim["id"]):
                self.assertIn(claim["claim_type"], INTERPRETIVE_TYPES)
                self.assertIs(claim["evidentiary"], False)
                self.assertTrue(claim["does_not_establish"])
                self.assertTrue(claim["depends_on"])

    def test_dependencies_are_known_forge_objects(self):
        for claim in self.doc["claims"]:
            with self.subTest(claim=claim["id"]):
                self.assertTrue(set(claim["depends_on"]) <= self.forge_ids)

    def test_no_prohibited_promotion_fields(self):
        for claim in self.doc["claims"]:
            with self.subTest(claim=claim["id"]):
                self.assertFalse(PROHIBITED_FIELDS & set(claim))

    def test_claim_ids_are_unique(self):
        ids = [claim["id"] for claim in self.doc["claims"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_forge_does_not_import_loom_or_bridge(self):
        for package in ("smc", "witness"):
            for path in (ROOT / package).rglob("*.py"):
                module = ".".join(path.relative_to(ROOT).parts[:-1])
                with self.subTest(path=str(path.relative_to(ROOT))):
                    self.assertEqual(forbidden_research_references(
                        path.read_text(encoding="utf-8"), module), [])

    def test_adversarial_reference_spellings(self):
        cases = (
            "from research import bridge",
            "import research.lab.mythic_compression_demo",
            "import importlib; importlib.import_module('research.bridge')",
            "from research.lab import numeric_symbolism_demo",
            "import research.historical",
            "open('research/bridge/claims.json')",
            "from research import bridge as b",
            "from ..research import bridge",
            "from ...research import bridge",
            "open('../research/bridge/claims.json')",
        )
        for package in ("smc.geometry", "witness"):
            for source in cases:
                with self.subTest(package=package, source=source):
                    self.assertTrue(forbidden_research_references(source, package))

    def test_static_scan_negative_controls(self):
        for source in ("from smc import receipts", "from . import exact",
                       "# import research.bridge", "x = 'ordinary research prose'",
                       "receipt = {'loom': []}"):
            self.assertEqual(forbidden_research_references(source, "smc"), [])


if __name__ == "__main__":
    unittest.main()
