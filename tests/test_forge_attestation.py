"""Deterministic and adversarial tests for the independent v1 SHA-256 inventory."""
import json
import tempfile
import unittest
from pathlib import Path

from audits.forge_attest import (
    DATA_FILES, MANIFEST, POLICY_FILES, RECEIPT_FILES,
    canonical, check, inventory,
)


def setup(tmp):
    root = Path(tmp)
    inputs = set(DATA_FILES) | set(POLICY_FILES) | set(RECEIPT_FILES) | {
        "smc/__init__.py", "smc/kernel.py", "witness/__init__.py", "witness/core.py",
    }
    for rel in sorted(inputs):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(("synthetic:" + rel).encode("utf-8"))
    return root


def commit(root, doc=None):
    path = root / MANIFEST
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(canonical(inventory(root) if doc is None else doc))


class TestForgeCodeDataAttestation(unittest.TestCase):
    def test_frozen_inventory_roundtrip_and_domain(self):
        with tempfile.TemporaryDirectory() as td:
            root = setup(td)
            doc = inventory(root)
            self.assertEqual(doc["schema"], "sgc-forge-code-data-attestation/1")
            self.assertEqual(doc["promotion"], "HOLD")
            self.assertEqual(doc["runtime"], "NOT_ATTESTED")
            commit(root)
            self.assertEqual(check(root), [])
            self.assertEqual(doc, inventory(root))

    def test_reject_data_tamper_and_no_automatic_repair(self):
        with tempfile.TemporaryDirectory() as td:
            root = setup(td)
            commit(root)
            saved = (root / MANIFEST).read_bytes()
            (root / DATA_FILES[0]).write_bytes(b"tampered")
            self.assertTrue(any("changed input" in x for x in check(root)))
            self.assertEqual(saved, (root / MANIFEST).read_bytes())

    def test_new_source_requires_new_manifest(self):
        with tempfile.TemporaryDirectory() as td:
            root = setup(td)
            commit(root)
            (root / "smc/new_producer.py").write_text("pass\n")
            self.assertTrue(any("newly added" in x for x in check(root)))

    def test_source_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root = setup(td)
            (root / "smc/untrusted.py").symlink_to(root / "witness/core.py")
            with self.assertRaisesRegex(ValueError, "symlinked protected input"):
                inventory(root)

    def test_missing_input_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            root = setup(td)
            (root / RECEIPT_FILES[0]).unlink()
            with self.assertRaisesRegex(ValueError, "missing or non-regular"):
                inventory(root)

    def test_duplicate_manifest_fields_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root = setup(td)
            commit(root)
            (root / MANIFEST).write_text('{"schema":1,"schema":2}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate manifest"):
                check(root)

    def test_actual_checkout_matches_committed_manifest(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(check(root), [])


if __name__ == "__main__":
    unittest.main()
