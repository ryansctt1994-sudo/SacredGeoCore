"""R2 evidence intake: integrity checks, never an independence certification."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from smc.receipts import sha256

MANIFEST = Path(__file__).resolve().parent / "receipts" / "MANIFEST.json"


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _nonexact(value):
    raise ValueError(f"non-exact JSON number: {value}")


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=_unique,
                      parse_float=_nonexact, parse_constant=_nonexact)


def _require_wire_json(value, path="$"):
    """Only values actually representable by the strict v0.1 JSON wire format.

    Do not silently coerce Fraction, tuple or arbitrary to_json() objects via
    the legacy receipt canonicalizer. A wire string is still just a string.
    """
    if value is None or type(value) in (bool, int, str):
        return
    if type(value) is list:
        for i, item in enumerate(value):
            _require_wire_json(item, f"{path}[{i}]")
        return
    if type(value) is dict:
        for key, item in value.items():
            if type(key) is not str:
                raise ValueError(f"non-string JSON key at {path}")
            _require_wire_json(item, f"{path}.{key}")
        return
    raise ValueError(f"non-wire JSON value at {path}: {type(value).__name__}")


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _strings(value):
    return isinstance(value, list) and all(_text(v) for v in value)


def _hex(value, lengths=(64,)):
    return (isinstance(value, str) and len(value) in lengths
            and re.fullmatch(r"[0-9a-f]+", value) is not None)


def _validate_attestation(attestation):
    if not isinstance(attestation, dict):
        raise ValueError("attestation must be an object")
    for key in ("os", "architecture", "precomparison_ref", "independence_statement"):
        if not _text(attestation.get(key)):
            raise ValueError(f"attestation.{key} must be nonempty text")
    for key in ("commands", "ambiguities"):
        if not _strings(attestation.get(key)):
            raise ValueError(f"attestation.{key} must be a list of strings")
    if not attestation["commands"]:
        raise ValueError("attestation.commands must not be empty")


def _validate_record(record):
    meta = record.get("reproducer")
    if not isinstance(meta, dict):
        raise ValueError("reproducer must be an object")
    for key in ("name_or_handle", "implementation_repo", "language", "runtime"):
        if not _text(meta.get(key)):
            raise ValueError(f"reproducer.{key} must be nonempty text")
    if not _hex(meta.get("commit"), (40, 64)):
        raise ValueError("reproducer.commit must be a full lowercase Git hash")
    if not _strings(meta.get("dependencies")):
        raise ValueError("reproducer.dependencies must be a list of strings")
    if not isinstance(record.get("invariants"), dict):
        raise ValueError("invariants must be an object")
    if not _hex(record.get("invariants_digest")):
        raise ValueError("invariants_digest must be lowercase SHA-256 hex")
    if type(record.get("self_checks_passed")) is not bool:
        raise ValueError("self_checks_passed must be a JSON boolean")
    if record.get("comparison") not in ("AGREE", "DISAGREE"):
        raise ValueError("comparison must be AGREE or DISAGREE")


def inspect_packet(packet, manifest):
    """Return an intake report. Caller must supply a trusted target manifest."""
    _require_wire_json(packet, "$packet")
    _require_wire_json(manifest, "$manifest")
    targets = manifest["receipts"]
    if not targets or any(not _hex(v["invariants_digest"]) for v in targets.values()):
        raise ValueError("invalid target manifest")
    if not isinstance(packet, dict) or packet.get("packet_version") != "smc-r2-packet/0.1":
        raise ValueError("unsupported packet_version")
    _validate_attestation(packet.get("attestation"))
    records = packet.get("records")
    if not isinstance(records, list) or not records:
        raise ValueError("records must be a nonempty list")
    # Apply canonical exact-value guard to the entire packet, not just invariants.
    packet_digest = sha256(packet)
    by_id = {}
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("each record must be an object")
        oid = record.get("object_id")
        if not isinstance(oid, str) or oid not in targets:
            raise ValueError(f"unknown object_id: {oid!r}")
        if oid in by_id:
            raise ValueError(f"duplicate object_id: {oid}")
        by_id[oid] = record

    rows = []
    for oid, target in sorted(targets.items()):
        expected = target["invariants_digest"]
        row = {"object_id": oid, "target_digest": expected, "status": "MISSING"}
        record = by_id.get(oid)
        if record is not None:
            try:
                _validate_record(record)
                observed = sha256(record["invariants"])
                row.update(computed_digest=observed,
                           declared_digest=record["invariants_digest"],
                           claimed_comparison=record["comparison"])
                if observed != record["invariants_digest"]:
                    row.update(status="INVALID", reason="declared digest mismatch")
                else:
                    actual = "AGREE" if observed == expected else "DISAGREE"
                    row["comparison_consistent"] = record["comparison"] == actual
                    if not record["self_checks_passed"]:
                        row["status"] = "SELF_CHECK_FAILED"
                    elif observed != expected:
                        row["status"] = "DIGEST_MISMATCH"
                    elif not row["comparison_consistent"]:
                        row.update(status="INVALID", reason="claimed comparison inconsistent")
                    else:
                        row["status"] = "DIGEST_MATCH"
            except (ValueError, TypeError) as exc:
                row.update(status="INVALID", reason=str(exc))
        rows.append(row)

    statuses = ("DIGEST_MATCH", "DIGEST_MISMATCH", "SELF_CHECK_FAILED", "INVALID", "MISSING")
    summary = {s: sum(row["status"] == s for row in rows) for s in statuses}
    report = {
        "report_version": "smc-r2-intake/0.1",
        "manifest_digest": sha256(manifest),
        "packet_digest": packet_digest,
        "objects": rows,
        "summary": summary,
        "all_target_digests_match": summary["DIGEST_MATCH"] == len(targets),
        "independence": "NOT VERIFIED",
        "R2": "NOT ESTABLISHED BY THIS REPORT",
        "governance": {"authority": "O0", "promotion": "HOLD", "production": "UNESTABLISHED"},
    }
    report["report_digest"] = sha256(report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", help="external reproduction packet JSON")
    args = parser.parse_args(argv)
    try:
        report = inspect_packet(load_json(args.packet), load_json(MANIFEST))
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as exc:
        print(f"invalid intake: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False))
    counts = report["summary"]
    return int(not counts["DIGEST_MATCH"] or any(
        counts[s] for s in ("DIGEST_MISMATCH", "SELF_CHECK_FAILED", "INVALID")))


if __name__ == "__main__":
    raise SystemExit(main())
