"""Executable FORGE isolation canaries; run only in the staged container.

The host repo is deliberately not mounted. This is a conformance check of
the restricted Docker launch, not proof against Docker or kernel compromise.
"""
from __future__ import annotations

import builtins
import importlib
import json
from pathlib import Path
import runpy
import socket
import sys

ROOT = Path("/work")
assert ROOT.is_dir(), "missing staged root"
sys.path.insert(0, str(ROOT))

# Positive controls: required FORGE inputs must be present.
for name in ("smc/kernel.py", "witness/core.py",
             "data/prereg_gec_stats_demo.json", "receipts/MANIFEST.json"):
    assert (ROOT / name).is_file(), f"missing FORGE file: {name}"

# Negative mount controls: no LOOM, research, other candidates or host paths.
for name in ("research", "loom", "candidate_evidence", "candidate_protocols",
             ".git", "home", "audits"):
    assert not (ROOT / name).exists(), f"unexpected mounted content: {name}"
assert not Path("/home/runner/work/SacredGeoCore").exists(), "host checkout visible"
for path in (ROOT / "research/bridge/claims.json",
             ROOT / "research/lab/metatron_gematria.py"):
    try:
        path.read_bytes()
    except (FileNotFoundError, PermissionError):
        pass
    else:
        raise AssertionError(f"LOOM data unexpectedly readable: {path}")

# Exercise multiple Python import paths, including reflection and generated code.
name = "".join(("rese", "arch"))
for fn in (
    lambda: importlib.import_module(name + ".bridge"),
    lambda: getattr(importlib, "import_module")(name),
    lambda: builtins.__import__(name),
    lambda: runpy.run_module(name + ".bridge"),
    lambda: builtins.exec("import " + name),
):
    try:
        fn()
    except (ModuleNotFoundError, ImportError):
        pass
    else:
        raise AssertionError("LOOM import unexpectedly succeeded")
assert name not in sys.modules, "LOOM unexpectedly cached in sys.modules"

# Container's staged root must not be writable by the unprivileged process.
try:
    (ROOT / "__write_probe__").write_text("unexpected write", encoding="utf-8")
except (OSError, PermissionError):
    pass
else:
    raise AssertionError("read-only FORGE mount is writable")

# A container with --network none should not be able to connect externally.
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.settimeout(0.5)
    try:
        sock.connect(("1.1.1.1", 53))
    except OSError:
        pass
    else:
        raise AssertionError("external network connection unexpectedly succeeded")

from smc.__main__ import cmd_verify

assert cmd_verify() == 0, "v0.1 receipt verification failed in isolated runtime"
print(json.dumps({
    "check": "FORGE_ONLY_CONTAINER_CONFORMANCE",
    "status": "PASS",
    "not_claimed": ["runtime noninterference proof", "R2", "authority promotion"],
}, sort_keys=True))
