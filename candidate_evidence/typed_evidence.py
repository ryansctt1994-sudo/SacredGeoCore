"""Experimental v1 typed invariant encoding, independent of legacy v0.1 receipts.

This module does NOT migrate, verify, or rehash existing receipt digests.
A schema_id must identify a separately reviewed semantic schema for each object.
"""
from __future__ import annotations

import hashlib
import json
import re
from fractions import Fraction

ENCODING = "smc-typed-invariants/1"
DOMAIN = b"SMC\x00R2\x00typed-invariants\x00v1\x00"
_INT = re.compile(r"(?:0|-?[1-9][0-9]*)\Z")


def _identifier(s, label):
    if type(s) is not str or not s or s.strip() != s or any(ord(c) < 32 for c in s):
        raise ValueError(f"{label} must be nonempty, trimmed text without controls")
    return s


def encode_value(value):
    """Explicit tagged tree; fraction and text never share a wire representation."""
    if value is None:
        return {"t": "null"}
    if type(value) is bool:
        return {"t": "bool", "v": value}
    if type(value) is int:
        return {"t": "int", "v": str(value)}
    if type(value) is str:
        return {"t": "str", "v": value}
    if type(value) is Fraction:
        return {"t": "rat", "n": str(value.numerator), "d": str(value.denominator)}
    if type(value) is list:
        return {"t": "list", "items": [encode_value(x) for x in value]}
    if type(value) is dict:
        if any(type(k) is not str for k in value):
            raise TypeError("typed evidence map keys must be strings")
        return {"t": "map", "entries": [[k, encode_value(value[k])] for k in sorted(value)]}
    raise TypeError(f"unsupported typed evidence value: {type(value).__name__}")


def _strict_pairs(pairs):
    out = {}
    for key, val in pairs:
        if key in out:
            raise ValueError("duplicate JSON object key")
        out[key] = val
    return out


def parse_json(raw):
    """Strict parse of a submitted typed envelope (no floats/duplicate keys)."""
    return json.loads(raw, object_pairs_hook=_strict_pairs,
                      parse_float=lambda _: (_ for _ in ()).throw(ValueError("float forbidden")),
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite forbidden")))


def _decimal(value, *, positive=False):
    if type(value) is not str or not _INT.fullmatch(value):
        raise ValueError("integer must use canonical decimal text")
    n = int(value)
    if positive and n <= 0:
        raise ValueError("denominator must be positive")
    return n


def validate_value(node):
    """Reject ambiguous, noncanonical and extra-field typed nodes."""
    if type(node) is not dict:
        raise ValueError("typed node must be an object")
    t = node.get("t")
    if t == "null" and set(node) == {"t"}:
        return
    if t == "bool" and set(node) == {"t", "v"} and type(node["v"]) is bool:
        return
    if t == "str" and set(node) == {"t", "v"} and type(node["v"]) is str:
        return
    if t == "int" and set(node) == {"t", "v"}:
        _decimal(node["v"])
        return
    if t == "rat" and set(node) == {"t", "n", "d"}:
        n = _decimal(node["n"])
        d = _decimal(node["d"], positive=True)
        if Fraction(n, d).numerator != n or Fraction(n, d).denominator != d:
            raise ValueError("rational must be reduced with positive denominator")
        return
    if t == "list" and set(node) == {"t", "items"} and type(node["items"]) is list:
        for item in node["items"]:
            validate_value(item)
        return
    if t == "map" and set(node) == {"t", "entries"} and type(node["entries"]) is list:
        previous = None
        for entry in node["entries"]:
            if type(entry) is not list or len(entry) != 2 or type(entry[0]) is not str:
                raise ValueError("map entries must be [string-key, typed-value]")
            key, child = entry
            if previous is not None and key <= previous:
                raise ValueError("map keys must be unique and sorted")
            previous = key
            validate_value(child)
        return
    raise ValueError("invalid or noncanonical typed node")


def envelope(object_id, schema_id, value):
    """Build v1 envelope; explicit reviewed schema ID is required, never inferred."""
    return {"encoding": ENCODING,
            "object_id": _identifier(object_id, "object_id"),
            "schema_id": _identifier(schema_id, "schema_id"),
            "value": encode_value(value)}


def canonical_typed_bytes(record):
    if type(record) is not dict or set(record) != {"encoding", "object_id", "schema_id", "value"}:
        raise ValueError("invalid typed envelope fields")
    if record["encoding"] != ENCODING:
        raise ValueError("unsupported typed encoding")
    _identifier(record["object_id"], "object_id")
    _identifier(record["schema_id"], "schema_id")
    validate_value(record["value"])
    return DOMAIN + json.dumps(record, sort_keys=True, ensure_ascii=False,
                               separators=(",", ":"), allow_nan=False).encode("utf-8")


def typed_digest(record):
    return hashlib.sha256(canonical_typed_bytes(record)).hexdigest()
