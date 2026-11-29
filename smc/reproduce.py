"""L6 - Reproduction: compare primary receipts with witness invariants."""
from __future__ import annotations

from .receipts import sha256

LEVELS = {
    "R0": "single implementation",
    "R1": "implementation-diverse internal witness (same project, same authoring process)",
    "R2": "independent reproduction by a separate party",
}


def compare(receipts: list[dict], witness: dict) -> dict:
    rows = []
    for r in receipts:
        oid = r["object_id"]
        w = witness.get(oid)
        if w is None:
            verdict = "UNWITNESSED"
        elif not w["self_checks_passed"]:
            verdict = "WITNESS_SELF_CHECK_FAILED"
        elif w["invariants_digest"] == r["invariants_digest"] and sha256(w["invariants"]) == r["invariants_digest"]:
            verdict = "AGREE"
        else:
            verdict = "DISAGREE"
        rows.append({"object_id": oid, "verdict": verdict, "primary_invariants_digest": r["invariants_digest"],
                     "witness_invariants_digest": w["invariants_digest"] if w else None,
                     "witness": w["witness"] if w else None})
    agree = sum(1 for x in rows if x["verdict"] == "AGREE")
    report = {
        "report": "SMC reproduction report",
        "level_achieved": "R1" if agree else "R0",
        "levels": LEVELS,
        "R2_independent_party": "NOT ESTABLISHED",
        "summary": {v: sum(1 for x in rows if x["verdict"] == v) for v in
                    ("AGREE", "DISAGREE", "UNWITNESSED", "WITNESS_SELF_CHECK_FAILED")},
        "objects": rows,
    }
    report["report_digest"] = sha256(report)
    return report
