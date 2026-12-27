"""Host-side adversarial tests of the staged FORGE-only container inputs."""
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from audits.runtime_isolation import (
    DECLARED_DATA, DECLARED_RECEIPTS, docker_command, run, stage_forge,
)


class TestRuntimeIsolationStage(unittest.TestCase):
    def make_source(self, root):
        for rel in ("smc/kernel.py", "smc/__init__.py", "witness/core.py",
                    "audits/runtime_probe.py", "research/bridge/claims.json",
                    "candidate_protocols/rng_v1.py"):
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("test input\n", encoding="utf-8")
        for folder, names in (("data", DECLARED_DATA),
                              ("receipts", DECLARED_RECEIPTS)):
            for name in names:
                path = root / folder / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("v0.1\n", encoding="utf-8")

    def test_stage_denies_loom_and_copies_only_declared_files(self):
        with tempfile.TemporaryDirectory() as td:
            parent = Path(td)
            source, target = parent / "source", parent / "stage"
            self.make_source(source)
            stage_forge(source, target)
            files = {p.relative_to(target).as_posix() for p in target.rglob("*")
                     if p.is_file()}
            expected = {"smc/kernel.py", "smc/__init__.py",
                        "witness/core.py", "runtime_probe.py"}
            expected |= {"data/" + v for v in DECLARED_DATA}
            expected |= {"receipts/" + v for v in DECLARED_RECEIPTS}
            self.assertEqual(files, expected)
            self.assertFalse((target / "research").exists())
            self.assertFalse((target / "candidate_protocols").exists())

    def test_restrictive_umask_leaves_stage_readable(self):
        with tempfile.TemporaryDirectory() as td:
            parent = Path(td)
            source, target = parent / "source", parent / "stage"
            self.make_source(source)
            old = os.umask(0o077)
            try:
                stage_forge(source, target)
            finally:
                os.umask(old)
            for path in (target, *target.rglob("*")):
                mode = stat.S_IMODE(path.stat().st_mode)
                self.assertEqual(mode, 0o755 if path.is_dir() else 0o644, path)

    def test_symlinked_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            parent = Path(td)
            source, target = parent / "source", parent / "stage"
            self.make_source(source)
            (source / "smc" / "malicious.py").symlink_to(source / "research/bridge/claims.json")
            with self.assertRaisesRegex(ValueError, "symlink"):
                stage_forge(source, target)

    def test_missing_declared_input_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            parent = Path(td)
            source, target = parent / "source", parent / "stage"
            self.make_source(source)
            (source / "data/demo_corpus_0.txt").unlink()
            with self.assertRaisesRegex(ValueError, "regular staged input"):
                stage_forge(source, target)

    def test_bad_image_and_protected_launch_flags(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaisesRegex(ValueError, "unreviewed runtime image"):
                docker_command(Path(td), "python:latest")
            args = docker_command(Path(td), "python:3.11-slim-bookworm")
            for important in ("--network", "none", "--read-only",
                              "--cap-drop", "ALL", "--security-opt",
                              "no-new-privileges", "--user", "65534:65534",
                              "--pids-limit", "--mount"):
                self.assertIn(important, args)
            self.assertIn("dst=/work,readonly", " ".join(args))
            self.assertEqual(args[-4:], ["python", "-I", "-S", "-B", "/work/runtime_probe.py"][-4:])

    def test_docker_required_no_host_fallback(self):
        with patch("audits.runtime_isolation.shutil.which", return_value=None):
            with self.assertRaisesRegex(RuntimeError, "Docker is required"):
                run(Path(__file__).resolve().parents[1], "python:3.11-slim-bookworm")


if __name__ == "__main__":
    unittest.main()
