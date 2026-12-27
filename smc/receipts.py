"""L5 - Canonicalization & receipts.

Canonical JSON: UTF-8, keys sorted, no insignificant whitespace, no floats.
Receipts carry no timestamps or host data, so the same code and the same spec
produce byte-identical receipts: the SHA-256 of a receipt is itself a
reproducibility check.
"""
from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from typing import Any

RECEIPT_VERSION = "smc-receipt/0.1"


class FloatInEvidence(TypeError):
    """Floats are forbidden in canonical evidence (use exact values or strings)."""


def _guard(obj: Any, path: str = "$") -> Any:
    if isinstance(obj, bool) or obj is None or isinstance(obj, (int, str)):
        return obj
    if isinstance(obj, float):
        raise FloatInEvidence(f"float at {path}: {obj!r}")
    if isinstance(obj, Fraction):
        return f"{obj.numerator}/{obj.denominator}" if obj.denominator != 1 else str(obj.numerator)
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if not isinstance(k, str):
                raise TypeError(f"non-string key at {path}: {k!r}")
            out[k] = _guard(v, f"{path}.{k}")
        return out
    if isinstance(obj, (list, tuple)):
        return [_guard(v, f"{path}[{i}]") for i, v in enumerate(obj)]
    if hasattr(obj, "to_json"):
        return _guard(obj.to_json(), path)
    raise TypeError(f"unserializable {type(obj).__name__} at {path}")


def canonical_bytes(obj: Any) -> bytes:
    return json.dumps(_guard(obj), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256(obj: Any) -> str:
    return hashlib.sha256(canonical_bytes(obj)).hexdigest()


def _check_status(checks: Any) -> str:
    if not isinstance(checks, list):
        raise TypeError("checks must be a list")
    for index, entry in enumerate(checks):
        if not isinstance(entry, dict):
            raise TypeError(f"checks[{index}] must be a dictionary")
        if not isinstance(entry.get("passed"), bool):
            raise TypeError(f"checks[{index}].passed must be a boolean")
    return "PASS" if checks and all(entry["passed"] for entry in checks) else "FAIL"


def make_receipt(*, object_id: str, domain: str, claim: dict, implementation: dict,
                 spec: dict, checks: list[dict], invariants: dict, loom: list | None = None,
                 notes: list | None = None) -> dict:
    """Assemble a receipt.  ``status`` is PASS only if every check passed."""
    status = _check_status(checks)
    body = {
        "receipt_version": RECEIPT_VERSION,
        "object_id": object_id,
        "domain": domain,
        "claim": claim,
        "implementation": implementation,
        "spec": spec,
        "checks": checks,
        "invariants": invariants,
        "invariants_digest": sha256(invariants),
        "loom": loom or [],
        "notes": notes or [],
        "status": status,
        "governance": {"authority": "O0", "promotion": "HOLD", "production": "UNESTABLISHED"},
    }
    body = _guard(body)
    body["receipt_digest"] = sha256(body)
    return body


def verify_receipt(receipt: dict) -> list[str]:
    """Return a list of integrity problems (empty list = intact)."""
    problems = []
    body = {k: v for k, v in receipt.items() if k != "receipt_digest"}
    if sha256(body) != receipt.get("receipt_digest"):
        problems.append("receipt_digest mismatch")
    if sha256(receipt.get("invariants", {})) != receipt.get("invariants_digest"):
        problems.append("invariants_digest mismatch")
    try:
        expected = _check_status(receipt.get("checks"))
    except TypeError as error:
        problems.append(str(error))
    else:
        if receipt.get("status") != expected:
            problems.append("status inconsistent with checks")
    return problems


def check(check_id: str, passed: bool, detail: Any = None) -> dict:
    if not isinstance(passed, bool):
        raise TypeError("passed must be a boolean")
    out = {"id": check_id, "passed": passed}
    if detail is not None:
        out["detail"] = detail
    return out
