"""Formal-proof evidence channel (parallel to receipts; never merged into them).

Lean proofs live in lean/ and are machine-checked by the CI job ``lean``.
This module records WHICH theorems exist, WHICH kernel object each one bears
on, and WHAT the Lean statement does and does not cover, bound to the Lean
sources by SHA-256.  Python cannot check Lean: the status of each entry is
whatever the CI job last established, and this file says so.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LEAN = REPO / "lean"

THEOREMS = [
    {"theorem": "SMC.ZPhi.phi_sq", "axioms": [], "statement": "φ² = φ + 1 in ℤ[φ]",
     "bears_on": "SGC.PENTAGRAM.PHI", "covers": "the defining identity of φ in the exact model"},
    {"theorem": "SMC.ZPhi.phi_unit", "axioms": [], "statement": "φ(φ − 1) = 1",
     "bears_on": "SGC.PENTAGRAM.PHI", "covers": "1/φ = φ − 1"},
    {"theorem": "SMC.ZPhi.phi_pow", "axioms": ["Quot.sound", "propext"], "statement": "∀ n, φⁿ⁺¹ = Fₙ + Fₙ₊₁φ",
     "bears_on": "SGC.PENTAGRAM.PHI", "covers": "Fibonacci coordinates of all powers of φ (by induction)"},
    {"theorem": "SMC.ZPhi.twoCos72_minpoly", "axioms": [], "statement": "(φ−1)² + (φ−1) − 1 = 0",
     "bears_on": "SGC.PENTAGRAM.PHI", "covers": "2cos72° input value satisfies its minimal polynomial"},
    {"theorem": "SMC.ZPhi.diag2_eq_phi_sq_side2", "axioms": [], "statement": "diagonal² = φ²·side² (chord law values)",
     "bears_on": "SGC.PENTAGRAM.PHI",
     "covers": "the golden ratio of the pentagon, squared, from the chord-law values",
     "not_covered": "the trigonometric values themselves; passing from squares to positive lengths"},
    {"theorem": "SMC.classification", "axioms": ["Classical.choice", "Quot.sound", "propext"], "statement": "3 ≤ p, 3 ≤ q, (p−2)(q−2) < 4  ↔  {p,q} ∈ the five",
     "bears_on": "SGC.PLATONIC", "covers": "the arithmetic classification, for all natural p, q",
     "not_covered": "equivalence of the angle condition with the inequality; existence of each solid"},
    {"theorem": "SMC.exactly_five", "axioms": [], "statement": "the list has 5 distinct entries",
     "bears_on": "SGC.PLATONIC", "covers": "count"},
]


def parse_audit(text: str) -> dict:
    """Parse `#print axioms` output into {theorem: sorted axiom list}."""
    import re
    out = {}
    for line in text.splitlines():
        m = re.match(r"'([^']+)' (does not depend on any axioms|depends on axioms: \[(.*)\])", line.strip())
        if m:
            out[m.group(1)] = sorted(a.strip() for a in (m.group(3) or "").split(",") if a.strip())
    return out


def check_audit(text: str) -> list[str]:
    """Compare Lean's axiom audit with the recorded axiom sets.  Any drift is a problem."""
    got = parse_audit(text)
    problems = []
    for t in THEOREMS:
        name = t["theorem"]
        if name not in got:
            problems.append(f"{name}: missing from audit output")
        elif got[name] != sorted(t["axioms"]):
            problems.append(f"{name}: axioms {got[name]} != recorded {sorted(t['axioms'])}")
    if any("sorryAx" in v for v in got.values()):
        problems.append("a theorem depends on sorryAx")
    return problems


def source_digests() -> dict:
    files = sorted(p for p in LEAN.rglob("*") if p.is_file() and p.suffix in {".lean", ".toml"}
                   and ".lake" not in p.parts) + [LEAN / "lean-toolchain"]
    return {p.relative_to(REPO).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def manifest() -> dict:
    return {
        "channel": "formal_proof",
        "prover": "Lean 4 (core only, no Mathlib)",
        "toolchain": (LEAN / "lean-toolchain").read_text().strip(),
        "checked_by": "GitHub Actions job `lean`: lake build, then `#print axioms` must match each "
                      "theorem's recorded axiom set exactly (and never include sorryAx)",
        "local_status": "NOT CHECKED LOCALLY: no Lean toolchain in the authoring environment",
        "relation_to_receipts": "parallel evidence; receipts are not modified by this channel",
        "theorems": THEOREMS,
        "sources": source_digests(),
    }
