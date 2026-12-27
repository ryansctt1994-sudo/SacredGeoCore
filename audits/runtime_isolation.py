"""Prepare a narrow FORGE-only checkout and run the actual kernel under Docker.

This is a containerized CI *conformance test*, not a Python sandbox or a
formal isolation proof. An available, trusted Docker daemon is required.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

# No research/LOOM content, candidate protocol, network, or host source mount.
SOURCE_SUBTREES = {"smc", "witness"}
DECLARED_DATA = {
    "demo_corpus_0.txt",
    "gematria_test_vectors.json",
    "prereg_gec_stats_demo.json",
}
# Exactly the nine committed objects + two v0.1 reports.
DECLARED_RECEIPTS = {
    "SGC.PENTAGRAM.PHI.json", "SGC.VESICA.json", "SGC.PLATONIC.json",
    "GEC.HEBREW.SYSTEMS.json", "GEC.STATS.DEMO.json",
    "EXM.HURWITZ_LADDER.json", "EXM.DERIVATIONS.json",
    "EXM.DERIVATIONS.SEDENION.json", "FW.SELFTEST.json",
    "MANIFEST.json", "REPRODUCTION.json",
}
ALLOWED_DOCKER_IMAGES = {
    "python:3.11-slim-bookworm",
    "python:3.12-slim-bookworm",
    "python:3.13-slim-bookworm",
}


def _copy_regular(source: Path, destination: Path) -> None:
    if source.is_symlink() or not source.is_file():
        raise ValueError(f"not a regular staged input: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(source.read_bytes())
    destination.chmod(0o644)


def _open_directories(stage: Path) -> None:
    """Let the container's non-root user in, whatever umask the host has."""
    for path in (stage, *stage.rglob("*")):
        if path.is_dir():
            path.chmod(0o755)


def stage_forge(root: Path, stage: Path) -> None:
    """Stage a consciously limited set of files; reject symlinked source trees."""
    root = Path(root).resolve()
    stage = Path(stage)
    if stage.is_symlink() or stage.resolve().is_relative_to(root):
        raise ValueError("stage must be outside the source repository")
    stage.mkdir(mode=0o755, parents=True, exist_ok=True)
    stage.chmod(0o755)
    for dirname in sorted(SOURCE_SUBTREES):
        directory = root / dirname
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError(f"missing or symlinked {dirname}/")
        paths = sorted(directory.rglob("*"))
        for source in paths:
            if source.is_symlink():
                raise ValueError(f"symlink in protected source: {source}")
            if source.is_file() and source.suffix == ".py":
                _copy_regular(source, stage / source.relative_to(root))
    for dirname, names in (("data", DECLARED_DATA),
                           ("receipts", DECLARED_RECEIPTS)):
        directory = root / dirname
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError(f"missing or symlinked {dirname}/")
        for filename in sorted(names):
            _copy_regular(directory / filename, stage / dirname / filename)
    _copy_regular(root / "audits" / "runtime_probe.py", stage / "runtime_probe.py")
    _open_directories(stage)


def docker_command(stage: Path, image: str) -> list[str]:
    """Construct explicit deny-by-default container policy, no local fallback."""
    if image not in ALLOWED_DOCKER_IMAGES:
        raise ValueError("unreviewed runtime image")
    return [
        "docker", "run", "--rm", "--network", "none", "--read-only",
        "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--user", "65534:65534", "--pids-limit", "64",
        "--memory", "768m", "--cpus", "2",
        "--tmpfs", "/tmp:rw,nosuid,nodev,noexec,size=16m",
        "--mount", "type=bind,src=" + str(stage.resolve()) + ",dst=/work,readonly",
        "--workdir", "/work",
        image, "python", "-I", "-S", "-B", "/work/runtime_probe.py",
    ]


def run(root: Path, image: str) -> int:
    if shutil.which("docker") is None:
        raise RuntimeError("Docker is required: fail closed, no host fallback")
    with tempfile.TemporaryDirectory(prefix="sgc-forge-only-") as td:
        stage = Path(td)
        stage_forge(root, stage)
        # Docker bind mounts retain the source directory permission bits.
        try:
            proc = subprocess.run(docker_command(stage, image), check=False,
                                  timeout=180, text=True)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("isolated FORGE verification timed out") from exc
        return proc.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True, choices=sorted(ALLOWED_DOCKER_IMAGES))
    args = parser.parse_args()
    return run(Path(__file__).resolve().parents[1], args.image)


if __name__ == "__main__":
    raise SystemExit(main())
