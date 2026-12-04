"""Candidate research metadata gate; deliberately outside the FORGE kernel."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "research"
FIELDS = {"source", "kind", "assumptions", "method", "negative_controls",
          "uncertainty", "evidence_ceiling", "reproduction_status"}
POLICY = {
    "INTERPRETIVE": ("INTERPRETATION_ONLY", {"NOT_APPLICABLE"}),
    "HISTORICAL": ("SOURCE_BEARING_CANDIDATE", {"NOT_ESTABLISHED"}),
    "SYNTHETIC_STATISTICAL": ("SYNTHETIC_MODEL_ONLY",
                              {"NOT_ESTABLISHED", "INTERNAL_REGRESSION_ONLY"}),
}


def load(path):
    def unique(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj:
                raise ValueError(f"duplicate JSON key: {k}")
            obj[k] = v
        return obj
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def inventory():
    expected = {}
    def add(id_, path, kind):
        if not isinstance(id_, str) or not id_.strip() or id_ in expected:
            raise ValueError(f"invalid or duplicate research id: {id_}")
        expected[id_] = (path.relative_to(ROOT).as_posix(), kind)
    path = RESEARCH / "bridge" / "claims.json"
    for claim in load(path)["claims"]:
        add(claim["id"], path, "INTERPRETIVE")
    for path in sorted((RESEARCH / "historical").glob("*.json")):
        add(load(path)["object_id"], path, "HISTORICAL")
    for path in sorted((RESEARCH / "results").glob("*.json")):
        add(load(path)["experiment_id"], path, "SYNTHETIC_STATISTICAL")
    return expected


def validate(doc, expected):
    """Return all detected structural/scope errors; does not certify the prose."""
    errors = []
    if not isinstance(doc, dict):
        return ["metadata must be an object"]
    for key, value in (("schema_version", "smc-research-metadata/0.1"),
                       ("authority", "O0"), ("promotion", "HOLD"),
                       ("standing", "CANDIDATE_UNRATIFIED")):
        if doc.get(key) != value:
            errors.append(f"invalid {key}")
    records = doc.get("records")
    if not isinstance(records, dict):
        return errors + ["records must be an object"]
    for id_ in sorted(set(expected) - set(records)):
        errors.append(f"missing metadata: {id_}")
    for id_ in sorted(set(records) - set(expected)):
        errors.append(f"unrecognized metadata: {id_}")
    for id_ in sorted(set(records) & set(expected)):
        record = records[id_]
        if not isinstance(record, dict) or set(record) != FIELDS:
            errors.append(f"{id_}: incorrect fields")
            continue
        source, kind = expected[id_]
        if record["source"] != source or record["kind"] != kind:
            errors.append(f"{id_}: incorrect source or kind")
        assumptions = record["assumptions"]
        if not isinstance(assumptions, list) or not assumptions or not all(
            isinstance(x, str) and x.strip() for x in assumptions
        ):
            errors.append(f"{id_}: missing assumptions")
        for field in ("method", "negative_controls", "uncertainty"):
            if not isinstance(record[field], str) or not record[field].strip():
                errors.append(f"{id_}: missing {field}")
        ceiling, reproduction = POLICY[kind]
        if record["evidence_ceiling"] != ceiling:
            errors.append(f"{id_}: invalid evidence ceiling")
        if not isinstance(record["reproduction_status"], str) or record["reproduction_status"] not in reproduction:
            errors.append(f"{id_}: invalid reproduction status")
    return errors


if __name__ == "__main__":
    errors = validate(load(RESEARCH / "claim_metadata.json"), inventory())
    for error in errors:
        print(error)
    if not errors:
        print("Research metadata gate passed; no evidence promotion.")
    raise SystemExit(bool(errors))
