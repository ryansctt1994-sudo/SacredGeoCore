"""Non-promoting v1 SHA-256 code/data inventory, separate from v0.1 receipts.

This does not attest the Python runtime, Docker image, kernel or all external
dependencies. A manifest digest is not a signature.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

DOMAIN = b"SGC-FORGE-CODE-DATA-ATTEST-v1\x00"
SCHEMA = "sgc-forge-code-data-attestation/1"
SOURCE_ROOTS = ("smc", "witness")
DATA_FILES = (
    "data/demo_corpus_0.txt",
    "data/gematria_test_vectors.json",
    "data/prereg_gec_stats_demo.json",
)
RECEIPT_FILES = tuple("receipts/" + name for name in (
    "SGC.PENTAGRAM.PHI.json", "SGC.VESICA.json", "SGC.PLATONIC.json",
    "GEC.HEBREW.SYSTEMS.json", "GEC.STATS.DEMO.json",
    "EXM.HURWITZ_LADDER.json", "EXM.DERIVATIONS.json",
    "EXM.DERIVATIONS.SEDENION.json", "FW.SELFTEST.json",
    "MANIFEST.json", "REPRODUCTION.json",
))
POLICY_FILES = ("audits/receipt_boundary.py", "audits/forge_attest.py")
MANIFEST = "attestations/forge-v0.1-code-data-v1.json"


def canonical(obj: object) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("ascii")


def _path(root: Path, rel: str) -> Path:
    if not rel or rel.startswith("/") or "\\" in rel or ".." in Path(rel).parts:
        raise ValueError(f"unsafe manifest path: {rel}")
    p = root / rel
    ancestor = root
    for part in Path(rel).parts[:-1]:
        ancestor = ancestor / part
        if ancestor.is_symlink():
            raise ValueError(f"symlinked input ancestor: {rel}")
    if p.is_symlink() or not p.is_file():
        raise ValueError(f"missing or non-regular input: {rel}")
    return p


def _tree(root: Path, dirname: str):
    start = root / dirname
    if start.is_symlink() or not start.is_dir():
        raise ValueError(f"missing or symlinked protected tree: {dirname}")
    for p in sorted(start.rglob("*")):
        if p.is_symlink():
            raise ValueError(f"symlinked protected input: {p.relative_to(root)}")
        if p.is_file() and p.suffix == ".py":
            yield p.relative_to(root).as_posix()


def inventory(root: Path) -> dict:
    """Independent versioned inventory; do not overwrite historical receipts."""
    root = Path(root)
    names = set(DATA_FILES) | set(RECEIPT_FILES) | set(POLICY_FILES)
    for dirname in SOURCE_ROOTS:
        names.update(_tree(root, dirname))
    if not {"smc/kernel.py", "witness/core.py"} <= names:
        raise ValueError("missing essential code files")
    rows = {}
    for rel in sorted(names):
        raw = _path(root, rel).read_bytes()
        rows[rel] = {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
    base = {
        "schema": SCHEMA,
        "scope": "historical-v0.1-code-data-and-receipt-inventory",
        "authority": "O0",
        "promotion": "HOLD",
        "reproduction": "R1_INTERNAL_ONLY",
        "runtime": "NOT_ATTESTED",
        "inputs": rows,
    }
    base["manifest_digest"] = hashlib.sha256(DOMAIN + canonical(base)).hexdigest()
    return base


def _load_strict(raw: bytes) -> object:
    def unique(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError(f"duplicate manifest field: {key}")
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def check(root: Path) -> list[str]:
    """Return finite integrity errors; never quietly repair a saved manifest."""
    root = Path(root)
    path = _path(root, MANIFEST)
    committed = _load_strict(path.read_bytes())
    actual = inventory(root)
    if committed == actual:
        return []
    if not isinstance(committed, dict):
        return ["committed attestation is not a JSON object"]
    failures = []
    if committed.get("manifest_digest") != actual["manifest_digest"]:
        failures.append("manifest digest differs")
    old = committed.get("inputs", {})
    if not isinstance(old, dict):
        failures.append("committed inputs are not a map")
        old = {}
    new = actual["inputs"]
    for name in sorted(set(old) | set(new)):
        if name not in old:
            failures.append(f"unreviewed newly added input: {name}")
        elif name not in new:
            failures.append(f"removed input: {name}")
        elif old[name] != new[name]:
            failures.append(f"changed input: {name}")
    if not failures:
        failures.append("attestation metadata differs")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--emit", action="store_true", help="print a *candidate* JSON manifest")
    group.add_argument("--check", action="store_true", help="compare committed digest inventory")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    if args.emit:
        print("ATTESTATION_JSON=" + canonical(inventory(root)).decode("ascii"))
        return 0
    errors = check(root)
    for error in errors:
        print(error)
    if errors:
        return 1
    print("FORGE v0.1 code/data SHA-256 attestation: MATCH (runtime not attested)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
