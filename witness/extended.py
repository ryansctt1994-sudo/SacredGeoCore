"""Additional implementation-diverse witnesses for the v0.1 kernel.

This module must not import :mod:`smc`.  It deliberately re-checks the two
objects that were left UNWITNESSED in the initial v0.1 handoff.
"""
from __future__ import annotations

import json
from fractions import Fraction as F
from itertools import product

from .core import DATA, _e, _mS, digest

WITNESS_ID = "smc-witness-r1/0.3"


# ---------------------------------------------------------------------------
# Sedenion derivations
#
# The primary kernel builds its Cayley-Dickson table and performs sparse exact
# elimination in smc.exceptional.derivations.  This witness instead uses the
# witness package's independently written Baez-convention sedenion product
# ((a,b)(c,d) = (ac - d b*, a* d + c b), built on Fano-rule octonions rather
# than the primary's convention), derives a signed basis table from it, and
# computes the rank by fraction-free Bareiss elimination over Z.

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


def _rank_bareiss(rows, ncols):
    """Rank over Q by fraction-free Bareiss elimination on an integer matrix.

    Differs from the primary kernel in arithmetic domain and algorithm: the
    primary performs sparse elimination over Fraction with pivot rows scaled
    to 1; this works on dense rows of Python ints, never forms a fraction,
    and uses Bareiss' exact division by the previous pivot (entries stay
    equal to minors of the matrix).  Every division is asserted exact, so an
    algorithmic slip fails loudly instead of producing a wrong rank.
    """
    M = [[r.get(c, 0) for c in range(ncols)] for r in rows]
    n = len(M)
    k, prev = 0, 1
    for c in range(ncols):
        piv = next((i for i in range(k, n) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[k], M[piv] = M[piv], M[k]
        pk = M[k][c]
        rowk = M[k]
        for i in range(k + 1, n):
            ri = M[i]
            f = ri[c]
            for j in range(c + 1, ncols):
                num = pk * ri[j] - f * rowk[j]
                q, rem = divmod(num, prev)
                if rem:
                    raise ArithmeticError("Bareiss division not exact")
                ri[j] = q
            ri[c] = 0
        prev = pk
        k += 1
        if k == n:
            break
    return k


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

    # deduplicate (up to sign) before the dense integer elimination
    uniq = {}
    for r in rows:
        items = sorted(r.items())
        if items[0][1] < 0:
            items = [(c, -v) for c, v in items]
        uniq[tuple(items)] = dict(items)
    return d * d - _rank_bareiss(list(uniq.values()), d * d)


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
# Independent model of the policy in docs/CLAIM_FIREWALL.md.  Differences from
# smc.firewall: no Claim objects or recursion - the JSON claim graph is
# evaluated iteratively in dependency (topological) order, and each rule is a
# row in a declarative table producing a reason code.  The case graph itself is
# shared *data* (data/firewall_cases.json); the policy is re-stated here.

_WARRANT = {  # evidentiary type -> alternative admissible evidence sets
    "MATH": [{"proof"}, {"formal_proof"}, {"exhaustive_computation"}],
    "COMPUTATIONAL": [{"receipt"}],
    "PHYSICAL": [{"physical_theory"}, {"empirical_data"}],
    "EMPIRICAL": [{"empirical_data"}],
    "HISTORICAL": [{"primary_source"}, {"secondary_scholarship"}],
    "STATISTICAL": [{"preregistration", "null_model", "multiple_testing_correction"}],
}
_INTERPRETIVE = {"SYMBOLIC", "PHILOSOPHICAL", "THEOLOGICAL"}
_NAMED = [  # (label, upstream source types, target type)
    ("GEMATRIA_MATCH => DIVINE_INTENT", {"COMPUTATIONAL", "SYMBOLIC"}, "THEOLOGICAL"),
    ("GEOMETRIC_SIMILARITY => CAUSATION", {"MATH", "SYMBOLIC", "COMPUTATIONAL"}, "PHYSICAL"),
    ("MATHEMATICAL_BEAUTY => PHYSICAL_TRUTH", {"MATH", "PHILOSOPHICAL"}, "PHYSICAL"),
    ("ANCIENT_SYMBOL => MODERN_MATHEMATICS", {"SYMBOLIC", "HISTORICAL"}, "MATH"),
    ("AI_DISCOVERY => PROOF", {"SPECULATIVE"}, "MATH"),
    ("MATHEMATICAL_TRUTH => THEOLOGICAL_PROOF", {"MATH"}, "THEOLOGICAL"),
]


def _topological(graph):
    order, state = [], {}
    for start in graph:
        stack = [(start, False)]
        while stack:
            node, done = stack.pop()
            if done:
                if state.get(node) != 2:
                    state[node] = 2
                    order.append(node)
                continue
            if state.get(node) == 2:
                continue
            if state.get(node) == 1:
                raise ValueError(f"cycle at {node}")
            state[node] = 1
            stack.append((node, True))
            for up in graph[node].get("derived_from", []):
                if state.get(up) != 2:
                    stack.append((up, False))
    return order


def _evaluate(graph):
    verdict = {}
    for cid in _topological(graph):
        n = graph[cid]
        t, ev = n["type"], set(n.get("evidence", []))
        ups = n.get("derived_from", [])
        up_types = {graph[u]["type"] for u in ups}
        codes = set()
        violated = []  # which gate failed, to attach named-promotion codes
        if ev == {"ai_suggestion"} and t != "SPECULATIVE":
            codes.add("AI_ONLY")
        if t in _WARRANT and not any(req <= ev for req in _WARRANT[t]):
            codes.add(f"INSUFFICIENT_WARRANT:{t}")
            violated.append(t)
        if t in _INTERPRETIVE and n.get("asserts_proof", False):
            codes.add(f"INTERPRETIVE_ASSERTS_PROOF:{t}")
            violated.append(t)
        if violated:
            codes |= {f"FORBIDDEN:{lab}" for lab, src, dst in _NAMED if dst == t and up_types & src}
        codes |= {f"UPSTREAM_REJECTED:{u}" for u in ups if not verdict[u]["accepted"]}
        verdict[cid] = {"accepted": not codes, "reason_codes": sorted(codes)}
    return verdict


def witness_firewall():
    spec = json.loads((DATA / "firewall_cases.json").read_text(encoding="utf-8"))
    v = _evaluate(spec["claims"])
    cases = [{"case": c["case"], "claim": c["claim"], "accepted": v[c["claim"]]["accepted"],
              "reason_codes": v[c["claim"]]["reason_codes"]} for c in spec["cases"]]
    ok = all(row["accepted"] == (c["expect"] == "accept") for row, c in zip(cases, spec["cases"]))
    # Expectations come from the case data, not from _NAMED, so a broken rule
    # table cannot also weaken the check that is supposed to catch it.
    ok = ok and all(f"FORBIDDEN:{row['case']}" in row["reason_codes"] for row in cases if " => " in row["case"])
    invariants = {"cases": cases, "claims": dict(sorted(v.items()))}
    return {
        "witness": WITNESS_ID,
        "self_checks_passed": ok,
        "invariants": invariants,
        "invariants_digest": digest(invariants),
    }


def run_extended() -> dict:
    return {
        "EXM.DERIVATIONS.SEDENION": witness_sedenion_derivations(),
        "FW.SELFTEST": witness_firewall(),
    }
