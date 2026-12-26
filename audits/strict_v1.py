"""Stricter, non-promoting checks layered over the frozen v0.1 kernel.

The v0.1 sources are pinned by the FORGE attestation, so known gaps in them are
closed here instead of by editing them:

* receipts: a check outcome must be a real boolean (v0.1 accepts any truthy value);
* firewall: a SPECULATIVE claim may not assert proof;
* fields: the pentagram radicand must be a non-square in Q(sqrt5);
* sources: an allowlist of imports, builtins and file access, where the v0.1
  boundary lint uses a denylist.

This is still static policy checking: no sandbox, no R2, no authority change.
"""
from __future__ import annotations

import ast
import json
from fractions import Fraction
from math import isqrt
from pathlib import Path

from smc.exact import QQ
from smc.firewall import Claim, ClaimType, audit
from smc.receipts import verify_receipt

GOVERNANCE = {"authority": "O0", "promotion": "HOLD", "production": "UNESTABLISHED"}
REPORTS = {"MANIFEST.json", "REPRODUCTION.json"}

ALLOWED_IMPORTS = frozenset({
    "__future__", "collections", "dataclasses", "enum", "fractions", "functools",
    "hashlib", "itertools", "json", "math", "pathlib", "random", "typing", "unicodedata",
})
CLI = "smc/__main__.py"
CLI_IMPORTS = frozenset({"subprocess", "sys"})
CLI_SYS_ATTRS = frozenset({"argv", "executable", "exit"})
FORBIDDEN_NAMES = frozenset({
    "__builtins__", "__import__", "__loader__", "__spec__", "breakpoint", "compile",
    "delattr", "eval", "exec", "getattr", "globals", "locals", "open", "setattr", "vars",
})
FORBIDDEN_ATTRS = frozenset({"__builtins__", "__dict__", "__globals__", "__subclasses__"})
FILE_READS = frozenset({"open", "read_bytes", "read_text"})
FILE_READERS = frozenset({CLI, "smc/data.py", "smc/kernel.py"})


def receipt_problems(receipt: object) -> list[str]:
    """Shape first (so malformed input is reported, not raised), then v0.1 integrity."""
    if not isinstance(receipt, dict):
        return ["receipt is not an object"]
    problems = []
    checks = receipt.get("checks")
    if not isinstance(checks, list) or not checks:
        problems.append("checks must be a non-empty list")
    else:
        ids = []
        for i, entry in enumerate(checks):
            if not isinstance(entry, dict):
                problems.append(f"checks[{i}] is not an object")
                continue
            if type(entry.get("passed")) is not bool:
                problems.append(f"checks[{i}].passed is not a boolean")
            if not isinstance(entry.get("id"), str) or not entry["id"]:
                problems.append(f"checks[{i}].id is not a non-empty string")
            else:
                ids.append(entry["id"])
        if len(ids) != len(set(ids)):
            problems.append("duplicate check id")
    if receipt.get("governance") != GOVERNANCE:
        problems.append("governance exceeds or differs from O0/HOLD/UNESTABLISHED")
    loom = receipt.get("loom")
    if not isinstance(loom, list) or any(
            not isinstance(n, dict) or n.get("evidentiary") is not False for n in loom):
        problems.append("loom notes must be explicitly non-evidentiary")
    claim = receipt.get("claim")
    firewall = claim.get("firewall") if isinstance(claim, dict) else None
    if not isinstance(firewall, dict) or firewall.get("accepted") is not True:
        problems.append("claim firewall did not accept")
    if problems:
        return problems
    try:
        return verify_receipt(receipt)
    except TypeError as exc:  # for example, a float in evidence
        return [f"not canonicalizable: {exc}"]


def firewall_problems(claim: Claim) -> list[str]:
    """v0.1 verdict plus: speculation, at any depth, may not assert proof."""
    problems = list(audit(claim).reasons)
    stack = [claim]
    while stack:
        current = stack.pop()
        if current.type is ClaimType.SPECULATIVE and current.asserts_proof:
            problems.append(f"SPECULATIVE claim {current.id} cannot assert proof")
        stack.extend(current.derived_from)
    return problems


def is_square_in_quadratic(a, b, d) -> bool:
    """Whether a + b*sqrt(d) is a square in Q(sqrt(d)), d a positive non-square.

    (x + y sqrt d)^2 = a + b sqrt d means x^2 + d y^2 = a and 2xy = b.  If b != 0,
    then x^2 = (a +/- n)/2 where n^2 = a^2 - d b^2 must be a rational square.
    """
    a, b, d = Fraction(a), Fraction(b), Fraction(d)
    if d <= 0 or QQ.is_square(d):
        raise ValueError("d must be a positive rational non-square")
    if b == 0:
        return QQ.is_square(a) or QQ.is_square(a / d)
    norm = a * a - d * b * b
    if not QQ.is_square(norm):
        return False
    n = Fraction(isqrt(norm.numerator), isqrt(norm.denominator))
    return any(QQ.is_square((a + s * n) / 2) for s in (1, -1))


def field_problems() -> list[str]:
    from smc.geometry.pentagram import K
    r = K.r
    if is_square_in_quadratic(r.a, r.b, r.field.r):
        return [f"{K.name}: radicand is a square, so signs and zero tests are unsound"]
    return []


def source_problems(root: Path) -> list[str]:
    root = Path(root)
    issues = []
    for path in sorted((root / "smc").rglob("*.py")):
        rel = path.relative_to(root).as_posix()
        allowed = ALLOWED_IMPORTS | (CLI_IMPORTS if rel == CLI else frozenset())
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
        except (SyntaxError, UnicodeError) as exc:
            issues.append(f"{rel}: unparsable source: {exc}")
            continue
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
                if any(a.name == "sys" and a.asname for a in node.names):
                    issues.append(f"{rel}:{node.lineno}: sys may not be aliased")
            elif isinstance(node, ast.ImportFrom) and not node.level:
                names = [node.module or ""]
                if node.module == "sys":
                    issues.append(f"{rel}:{node.lineno}: import sys as a module, not its members")
            for name in names:
                if name.split(".")[0] not in allowed | {"smc"}:
                    issues.append(f"{rel}:{node.lineno}: import not on allowlist: {name}")
            if isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
                issues.append(f"{rel}:{node.lineno}: forbidden name: {node.id}")
            elif isinstance(node, ast.Attribute):
                if node.attr in FORBIDDEN_ATTRS:
                    issues.append(f"{rel}:{node.lineno}: forbidden attribute: {node.attr}")
                if node.attr in FILE_READS and rel not in FILE_READERS:
                    issues.append(f"{rel}:{node.lineno}: file read outside declared loaders: {node.attr}")
                if (isinstance(node.value, ast.Name) and node.value.id == "sys"
                        and node.attr not in CLI_SYS_ATTRS):
                    issues.append(f"{rel}:{node.lineno}: sys attribute not on allowlist: {node.attr}")
    return issues


def scan(root: Path) -> list[str]:
    root = Path(root)
    issues = source_problems(root) + field_problems()
    paths = [p for p in sorted((root / "receipts").glob("*.json")) if p.name not in REPORTS]
    if not paths:
        issues.append("receipts/: no object receipts found")
    for path in paths:
        try:
            receipt = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as exc:
            issues.append(f"{path.name}: invalid JSON: {exc}")
            continue
        issues += [f"{path.name}: {p}" for p in receipt_problems(receipt)]
    return issues


def main() -> int:
    issues = scan(Path(__file__).resolve().parents[1])
    for issue in issues:
        print(issue)
    if not issues:
        print("SMC strict v1 checks: PASS (static policy only; no promotion)")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
