"""Additional implementation-diverse witnesses for the v0.1 kernel.

This module must not import :mod:`smc`.  It deliberately re-checks the two
objects that were left UNWITNESSED in the initial v0.1 handoff.
"""
from __future__ import annotations

from fractions import Fraction as F
from itertools import product

from .core import _e, _mS, digest

WITNESS_ID = "smc-witness-r1/0.2"


# ---------------------------------------------------------------------------
# Sedenion derivations
#
# The primary kernel builds its Cayley-Dickson table and performs sparse exact
# elimination in smc.exceptional.derivations.  This witness instead uses the
# witness package's independently written Baez-convention sedenion product,
# derives a signed basis table from that product, and performs a separate
# row-echelon calculation over Q.

def _basis_table_sedenions():
    d = 16
    E = [_e(d, i) for i in range(d)]
    table = [[None for _ in range(d)] for _ in range(d)]
    for i, j in product(range(d), repeat=2):
        v = _mS(E[i], E[j])
        nz = [(k, c) for k, c in enumerate(v) if c]
        if len(nz) != 1 or nz[0][1] not in (F(1), F(-1)):
            raise AssertionError(f"basis product e{i}e{j} is not signed-basis: {v}")
        k, s = nz[0]
        table[i][j] = (int(s), k)
    return table


def _rank_sparse(rows):
    """Exact row-echelon rank over Q using sparse dictionaries.

    Rows are normalized only when they become pivots.  Unlike the primary
    implementation, this routine is local to the witness package and operates
    on the signed basis table derived above.
    """
    pivots = {}
    rank = 0
    for original in rows:
        row = {c: F(v) for c, v in original.items() if v}
        while row:
            c = min(row)
            pivot = pivots.get(c)
            if pivot is None:
                lead = row[c]
                row = {cc: vv / lead for cc, vv in row.items()}
                pivots[c] = row
                rank += 1
                break
            factor = row[c]
            for cc, vv in pivot.items():
                nv = row.get(cc, F(0)) - factor * vv
                if nv:
                    row[cc] = nv
                else:
                    row.pop(cc, None)
    return rank


def _sedenion_derivation_dimension():
    d = 16
    T = _basis_table_sedenions()
    var = lambda a, i: a * d + i

    rows = []
    for i, j in product(range(d), repeat=2):
        sij, m = T[i][j]
        # Component form of
        #   D(e_i e_j) - D(e_i)e_j - e_i D(e_j) = 0.
        for comp in range(d):
            row = {}

            def add(col, value):
                nv = row.get(col, 0) + value
                if nv:
                    row[col] = nv
                else:
                    row.pop(col, None)

            add(var(comp, m), sij)
            for a in range(d):
                s1, k1 = T[a][j]
                if k1 == comp:
                    add(var(a, i), -s1)
                s2, k2 = T[i][a]
                if k2 == comp:
                    add(var(a, j), -s2)
            if row:
                rows.append(row)

    return d * d - _rank_sparse(rows)


def witness_sedenion_derivations():
    dim = _sedenion_derivation_dimension()
    invariants = {"derivation_dimensions": {"S": dim}}
    return {
        "witness": WITNESS_ID,
        "self_checks_passed": dim == 14,
        "invariants": invariants,
        "invariants_digest": digest(invariants),
    }


# ---------------------------------------------------------------------------
# Claim Firewall
#
# This is intentionally a different representation from smc.firewall.  The
# witness models only the public policy surface required by FW.SELFTEST:
# evidentiary claim types require admissible evidence; interpretive claims may
# not assert proof; AI-only evidence is speculative.

_EVIDENCE_REQUIREMENTS = {
    "MATH": (frozenset({"proof"}), frozenset({"formal_proof"}), frozenset({"exhaustive_computation"})),
    "COMPUTATIONAL": (frozenset({"receipt"}),),
    "PHYSICAL": (frozenset({"physical_theory"}), frozenset({"empirical_data"})),
    "EMPIRICAL": (frozenset({"empirical_data"}),),
    "HISTORICAL": (frozenset({"primary_source"}), frozenset({"secondary_scholarship"})),
    "STATISTICAL": (
        frozenset({"preregistration", "null_model", "multiple_testing_correction"}),
    ),
}
_INTERPRETIVE = {"SYMBOLIC", "PHILOSOPHICAL", "THEOLOGICAL"}


def _policy_accepts(kind, evidence=(), *, asserts_proof=False):
    evidence = frozenset(evidence)
    if evidence == {"ai_suggestion"} and kind != "SPECULATIVE":
        return False
    if kind in _EVIDENCE_REQUIREMENTS:
        if not any(req <= evidence for req in _EVIDENCE_REQUIREMENTS[kind]):
            return False
    if kind in _INTERPRETIVE and asserts_proof:
        return False
    return True


def witness_firewall():
    cases = [
        {
            "case": "GEMATRIA_MATCH => DIVINE_INTENT",
            "accepted": _policy_accepts("THEOLOGICAL", {"argument"}, asserts_proof=True),
        },
        {
            "case": "GEOMETRIC_SIMILARITY => CAUSATION",
            "accepted": _policy_accepts("PHYSICAL"),
        },
        {
            "case": "MATHEMATICAL_BEAUTY => PHYSICAL_TRUTH",
            "accepted": _policy_accepts("PHYSICAL"),
        },
        {
            "case": "ANCIENT_SYMBOL => MODERN_MATHEMATICS",
            "accepted": _policy_accepts("MATH"),
        },
        {
            "case": "AI_DISCOVERY => PROOF",
            "accepted": _policy_accepts("MATH", {"ai_suggestion"}),
        },
        {
            "case": "MATHEMATICAL_TRUTH => THEOLOGICAL_PROOF",
            "accepted": _policy_accepts("THEOLOGICAL", {"argument"}, asserts_proof=True),
        },
        {
            "case": "interpretation_permitted",
            "accepted": _policy_accepts("THEOLOGICAL", {"argument"}),
        },
        {
            "case": "speculation_permitted",
            "accepted": _policy_accepts("SPECULATIVE", {"ai_suggestion"}),
        },
        {
            "case": "math_with_exhaustive_computation",
            "accepted": _policy_accepts("MATH", {"exhaustive_computation"}),
        },
    ]
    expected = [False, False, False, False, False, False, True, True, True]
    invariants = {"cases": cases}
    return {
        "witness": WITNESS_ID,
        "self_checks_passed": [row["accepted"] for row in cases] == expected,
        "invariants": invariants,
        "invariants_digest": digest(invariants),
    }


def run_extended() -> dict:
    return {
        "EXM.DERIVATIONS.SEDENION": witness_sedenion_derivations(),
        "FW.SELFTEST": witness_firewall(),
    }
