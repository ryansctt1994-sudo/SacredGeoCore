"""Validate full site records against data/site_record_schema_v0.1.json.

    python -m sacredgeo.records FILE.json    # a JSON array of site records

Standard library only.  The schema file stays the single source of field rules:
this module interprets the JSON Schema keywords that file uses, and refuses to
run if the schema gains a keyword it does not understand.  It adds the rules
the schema cannot express: chronology order and completeness, and unique site_id.

A valid record is well-formed.  It is not thereby accurate, or evidence.
"""
from __future__ import annotations

import json
import sys
from datetime import date
from functools import lru_cache
from math import isfinite
from pathlib import Path

from .site import SiteRecord

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "data" / "site_record_schema_v0.1.json"
ANNOTATIONS = {"$schema", "$id", "title"}


def _is_number(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return False
    try:
        return isfinite(v)
    except OverflowError:
        return False


TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
    "integer": lambda v: type(v) is int,  # stricter than JSON Schema: 1.0 is refused
    "number": _is_number,
}
KEYWORDS = {"type", "enum", "required", "properties", "additionalProperties", "minLength",
            "minimum", "maximum", "exclusiveMaximum", "items", "uniqueItems", "format"}


def _check_schema(schema, path="$"):
    unknown = set(schema) - KEYWORDS - ANNOTATIONS
    if unknown:
        raise ValueError(f"unsupported schema keywords at {path}: {sorted(unknown)}")
    if schema.get("format", "date") != "date" or schema.get("additionalProperties", False) is not False:
        raise ValueError(f"unsupported schema value at {path}")
    for name, sub in schema.get("properties", {}).items():
        _check_schema(sub, f"{path}.{name}")
    if "items" in schema:
        _check_schema(schema["items"], f"{path}[]")


@lru_cache(maxsize=1)
def _schema():
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    _check_schema(schema)
    return schema


def _is_date(text):
    try:
        return date.fromisoformat(text).isoformat() == text
    except ValueError:
        return False


def _validate(value, schema, path):
    if "type" in schema:
        types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(TYPES[t](value) for t in types):
            return [f"{path}: expected {' or '.join(types)}"]
    if "enum" in schema and not (isinstance(value, str) and value in schema["enum"]):
        return [f"{path}: must be one of {schema['enum']}"]
    errors = []
    if isinstance(value, dict):
        props = schema.get("properties", {})
        errors += [f"{path}.{k}: missing" for k in schema.get("required", []) if k not in value]
        for key, item in value.items():
            if key in props:
                errors += _validate(item, props[key], f"{path}.{key}")
            elif schema.get("additionalProperties") is False:
                errors.append(f"{path}.{key}: unexpected field")
    elif isinstance(value, list):
        for i, item in enumerate(value):
            errors += _validate(item, schema.get("items", {}), f"{path}[{i}]")
        if schema.get("uniqueItems") and any(v in value[:i] for i, v in enumerate(value)):
            errors.append(f"{path}: duplicate items")
    elif isinstance(value, str):
        if "minLength" in schema and len(value.strip()) < schema["minLength"]:
            errors.append(f"{path}: empty text")
        if "format" in schema and not _is_date(value):
            errors.append(f"{path}: must be a YYYY-MM-DD date")
    elif _is_number(value):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: below {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: above {schema['maximum']}")
        if "exclusiveMaximum" in schema and value >= schema["exclusiveMaximum"]:
            errors.append(f"{path}: must be below {schema['exclusiveMaximum']}")
    return errors


def record_errors(record: object) -> list[str]:
    """All problems in one record; an empty list means it is well-formed."""
    errors = _validate(record, _schema(), "$")
    if errors:
        return errors
    chron = record["chronology"]
    start, end = chron.get("start_year"), chron.get("end_year")
    if chron["status"] == "RANGE" and (start is None or end is None):
        errors.append("$.chronology: RANGE needs start_year and end_year")
    if chron["status"] == "DATED" and start is None and end is None:
        errors.append("$.chronology: DATED needs a year")
    if start is not None and end is not None and start > end:
        errors.append("$.chronology: start_year is after end_year")
    return errors


def dataset_errors(records: object) -> list[str]:
    if not isinstance(records, list):
        return ["dataset must be a JSON array of records"]
    errors, seen = [], {}
    for i, record in enumerate(records):
        errors += [f"record {i}: {e}" for e in record_errors(record)]
        site_id = record.get("site_id") if isinstance(record, dict) else None
        if isinstance(site_id, str):
            if site_id in seen:
                errors.append(f"record {i}: site_id {site_id!r} repeats record {seen[site_id]}")
            seen.setdefault(site_id, i)
    return errors


def to_site_record(record: dict) -> SiteRecord:
    """The computational subset of a valid full record."""
    errors = record_errors(record)
    if errors:
        raise ValueError("; ".join(errors))
    coords, chron = record["coordinates"], record["chronology"]
    site = SiteRecord(
        site_id=record["site_id"], name=record["name"],
        latitude_deg=coords["latitude_deg"], longitude_deg=coords["longitude_deg"],
        coordinate_uncertainty_m=coords["uncertainty_m"], site_type=record["site_type"],
        source_uri=record["provenance"]["source_uri"], evidence_grade=record["evidence_grade"],
        culture=record.get("culture"), tradition=record.get("tradition"),
        date_start_year=chron.get("start_year"), date_end_year=chron.get("end_year"))
    site.validate()
    return site


def loads(text: str) -> object:
    """JSON without the silent cases: duplicate keys and NaN/Infinity are errors."""
    def unique(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError(f"duplicate field: {key}")
            out[key] = value
        return out

    def refuse(token):
        raise ValueError(f"non-finite number: {token}")
    return json.loads(text, object_pairs_hook=unique, parse_constant=refuse)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    try:
        records = loads(Path(argv[0]).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"cannot read dataset: {exc}")
        return 1
    errors = dataset_errors(records)
    for error in errors:
        print(error)
    if not errors:
        print(f"{len(records)} record(s) well-formed (format only; accuracy not assessed)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
