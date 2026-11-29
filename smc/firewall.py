"""The Claim Firewall.

Doctrine: *Meaning may motivate inquiry. It cannot manufacture evidence.*

Claim types are immutable.  There is no operation that changes a claim's type.
"Promotion" can only mean asserting a *new* claim of another type, and the new
claim is judged solely by evidence that is admissible for its own type.
Upstream claims of interpretive types are never admissible evidence for
evidentiary types, so e.g. a gematria match can motivate a theological reading
but can never be counted toward a MATH, PHYSICAL, EMPIRICAL or STATISTICAL claim
- and no amount of mathematical truth is admissible as a THEOLOGICAL *proof*.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class ClaimType(str, Enum):
    MATH = "MATH"
    COMPUTATIONAL = "COMPUTATIONAL"
    PHYSICAL = "PHYSICAL"
    EMPIRICAL = "EMPIRICAL"
    HISTORICAL = "HISTORICAL"
    STATISTICAL = "STATISTICAL"
    SYMBOLIC = "SYMBOLIC"
    PHILOSOPHICAL = "PHILOSOPHICAL"
    THEOLOGICAL = "THEOLOGICAL"
    SPECULATIVE = "SPECULATIVE"


EVIDENTIARY = {ClaimType.MATH, ClaimType.COMPUTATIONAL, ClaimType.PHYSICAL,
               ClaimType.EMPIRICAL, ClaimType.STATISTICAL, ClaimType.HISTORICAL}
INTERPRETIVE = {ClaimType.SYMBOLIC, ClaimType.PHILOSOPHICAL, ClaimType.THEOLOGICAL}


class EvidenceKind(str, Enum):
    PROOF = "proof"                              # human-readable proof / textbook theorem with citation
    FORMAL_PROOF = "formal_proof"                # machine-checked (e.g. Lean) proof artifact
    EXHAUSTIVE_COMPUTATION = "exhaustive_computation"  # exact, finite, complete check
    RECEIPT = "receipt"                          # SMC computation receipt
    WITNESS = "witness"                          # implementation-diverse reproduction
    SAMPLED_COMPUTATION = "sampled_computation"  # spot checks; never a proof
    PHYSICAL_THEORY = "physical_theory"          # published physical model
    EMPIRICAL_DATA = "empirical_data"            # observation / experiment
    PRIMARY_SOURCE = "primary_source"
    SECONDARY_SCHOLARSHIP = "secondary_scholarship"
    PREREGISTRATION = "preregistration"
    NULL_MODEL = "null_model"
    MULTIPLE_TESTING_CORRECTION = "multiple_testing_correction"
    TRADITION = "tradition"                      # documented symbolic/interpretive tradition
    ARGUMENT = "argument"                        # philosophical / theological reasoning
    AI_SUGGESTION = "ai_suggestion"              # model output: a candidate, never a warrant


@dataclass(frozen=True)
class Evidence:
    kind: EvidenceKind
    ref: str


# For each evidentiary type: a list of alternative requirement sets; a claim is
# warranted if its evidence covers ANY one set completely.
REQUIREMENTS: dict[ClaimType, list[set[EvidenceKind]]] = {
    ClaimType.MATH: [{EvidenceKind.PROOF}, {EvidenceKind.FORMAL_PROOF}, {EvidenceKind.EXHAUSTIVE_COMPUTATION}],
    ClaimType.COMPUTATIONAL: [{EvidenceKind.RECEIPT}],
    ClaimType.PHYSICAL: [{EvidenceKind.PHYSICAL_THEORY}, {EvidenceKind.EMPIRICAL_DATA}],
    ClaimType.EMPIRICAL: [{EvidenceKind.EMPIRICAL_DATA}],
    ClaimType.HISTORICAL: [{EvidenceKind.PRIMARY_SOURCE}, {EvidenceKind.SECONDARY_SCHOLARSHIP}],
    ClaimType.STATISTICAL: [{EvidenceKind.PREREGISTRATION, EvidenceKind.NULL_MODEL,
                             EvidenceKind.MULTIPLE_TESTING_CORRECTION}],
}

# Named forbidden promotions from the baseline document:
# (label, upstream types, target type)
FORBIDDEN_PROMOTIONS = [
    ("GEMATRIA_MATCH => DIVINE_INTENT", {ClaimType.COMPUTATIONAL, ClaimType.SYMBOLIC}, ClaimType.THEOLOGICAL),
    ("GEOMETRIC_SIMILARITY => CAUSATION", {ClaimType.MATH, ClaimType.SYMBOLIC, ClaimType.COMPUTATIONAL}, ClaimType.PHYSICAL),
    ("MATHEMATICAL_BEAUTY => PHYSICAL_TRUTH", {ClaimType.MATH, ClaimType.PHILOSOPHICAL}, ClaimType.PHYSICAL),
    ("ANCIENT_SYMBOL => MODERN_MATHEMATICS", {ClaimType.SYMBOLIC, ClaimType.HISTORICAL}, ClaimType.MATH),
    ("AI_DISCOVERY => PROOF", {ClaimType.SPECULATIVE}, ClaimType.MATH),
    ("MATHEMATICAL_TRUTH => THEOLOGICAL_PROOF", {ClaimType.MATH}, ClaimType.THEOLOGICAL),
]


@dataclass(frozen=True)
class Claim:
    id: str
    type: ClaimType
    statement: str
    evidence: tuple[Evidence, ...] = ()
    derived_from: tuple["Claim", ...] = ()
    # For interpretive claims: an author may *call* it proof; the firewall refuses that.
    asserts_proof: bool = False


@dataclass
class Verdict:
    claim_id: str
    accepted: bool
    reasons: list[str] = field(default_factory=list)   # human-readable
    codes: set[str] = field(default_factory=set)       # spec-defined reason codes (docs/CLAIM_FIREWALL.md)


def _covers(kinds: set[EvidenceKind], reqs: list[set[EvidenceKind]]) -> bool:
    return any(r <= kinds for r in reqs)


def _fire_named(v: Verdict, claim: Claim, up_types: set) -> None:
    for label, src, dst in FORBIDDEN_PROMOTIONS:
        if dst is claim.type and up_types & src:
            v.reasons.append(f"forbidden promotion: {label}")
            v.codes.add(f"FORBIDDEN:{label}")


def audit(claim: Claim) -> Verdict:
    """Judge a claim.  Reason codes (stable, specified in docs/CLAIM_FIREWALL.md):

    AI_ONLY                          evidence is only AI suggestion and type != SPECULATIVE
    INSUFFICIENT_WARRANT:<TYPE>      evidentiary type lacks every admissible evidence set
    INTERPRETIVE_ASSERTS_PROOF:<TYPE>
    FORBIDDEN:<label>                named promotion; fires alongside the two codes above
                                     when the target type matches and an upstream type is a source
    UPSTREAM_REJECTED:<claim id>     a directly derived-from claim is itself rejected
    """
    v = Verdict(claim.id, True)
    kinds = {e.kind for e in claim.evidence}
    up_types = {c.type for c in claim.derived_from}

    # 1. AI output is never warrant for anything except SPECULATIVE.
    if kinds == {EvidenceKind.AI_SUGGESTION} and claim.type is not ClaimType.SPECULATIVE:
        v.accepted = False
        v.reasons.append("AI proposes; deterministic verification decides: AI suggestion alone warrants only SPECULATIVE")
        v.codes.add("AI_ONLY")

    # 2. Evidentiary claims must be warranted by admissible evidence of their own kind.
    if claim.type in REQUIREMENTS and not _covers(kinds, REQUIREMENTS[claim.type]):
        v.accepted = False
        need = " OR ".join("+".join(sorted(k.value for k in r)) for r in REQUIREMENTS[claim.type])
        v.reasons.append(f"{claim.type.value} claim lacks admissible evidence (needs {need})")
        v.codes.add(f"INSUFFICIENT_WARRANT:{claim.type.value}")
        _fire_named(v, claim, up_types)

    # 3. Interpretive claims are admissible as interpretation only; they may never
    #    be presented as proof, whatever they derive from.
    if claim.type in INTERPRETIVE and claim.asserts_proof:
        v.accepted = False
        v.reasons.append(f"{claim.type.value} claim may interpret but cannot assert proof")
        v.codes.add(f"INTERPRETIVE_ASSERTS_PROOF:{claim.type.value}")
        _fire_named(v, claim, up_types)

    # 4. Upstream claims must themselves pass (applied recursively).
    for up in claim.derived_from:
        uv = audit(up)
        if not uv.accepted:
            v.accepted = False
            v.reasons.append(f"upstream claim {up.id} rejected: {'; '.join(uv.reasons)}")
            v.codes.add(f"UPSTREAM_REJECTED:{up.id}")
    return v


def claims_from_graph(graph: dict) -> dict[str, Claim]:
    """Build Claim objects from the JSON claim-graph format of data/firewall_cases.json."""
    built: dict[str, Claim] = {}

    def build(cid: str) -> Claim:
        if cid not in built:
            n = graph[cid]
            built[cid] = Claim(cid, ClaimType(n["type"]), n.get("statement", ""),
                               tuple(Evidence(EvidenceKind(k), "-") for k in n.get("evidence", [])),
                               tuple(build(u) for u in n.get("derived_from", [])),
                               bool(n.get("asserts_proof", False)))
        return built[cid]

    for cid in graph:
        build(cid)
    return built


def claim_record(claim: Claim) -> dict:
    """Serializable claim record for receipts."""
    verdict = audit(claim)
    return {
        "id": claim.id,
        "type": claim.type.value,
        "statement": claim.statement,
        "evidence": [{"kind": e.kind.value, "ref": e.ref} for e in claim.evidence],
        "firewall": {"accepted": verdict.accepted, "reasons": verdict.reasons,
                     "reason_codes": sorted(verdict.codes)},
    }
