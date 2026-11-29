"""Exact derivation algebras  Der(A) = { D linear : D(xy) = D(x)y + xD(y) }.

The defining condition is linear in the d^2 entries of D; we build that linear
system from the structure constants and compute its rank exactly over Q.
dim Der(O) = 14 is the dimension of the compact Lie algebra g2 (Cartan 1914).
The kernel computes the dimension; it does NOT verify that the resulting Lie
algebra is isomorphic to g2, nor anything about the group G2 itself.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import product

from .cayley_dickson import table


def rank_exact(rows, ncols):
    """Rank of a sparse matrix (list of {col: Fraction}) over Q."""
    pivots = {}  # col -> row dict with leading coefficient 1 at col
    rank = 0
    for r in rows:
        r = {c: v for c, v in r.items() if v != 0}
        while r:
            c = min(r)
            if c in pivots:
                f = r[c]
                for cc, vv in pivots[c].items():
                    nv = r.get(cc, 0) - f * vv
                    if nv:
                        r[cc] = nv
                    else:
                        r.pop(cc, None)
            else:
                inv = 1 / Fraction(r[c])
                pivots[c] = {cc: vv * inv for cc, vv in r.items()}
                rank += 1
                break
    return rank


def derivation_dimension(n):
    d = 1 << n
    T = table(n)
    var = lambda a, i: a * d + i  # D[a][i]: coefficient of e_a in D(e_i)
    rows = []
    for i, j in product(range(d), repeat=2):
        s, m = T[i][j]
        # component-wise: s*D(e_m) - D(e_i) e_j - e_i D(e_j) = 0
        eq = [dict() for _ in range(d)]
        for a in range(d):
            eq[a][var(a, m)] = eq[a].get(var(a, m), 0) + s
            s1, k1 = T[a][j]
            eq[k1][var(a, i)] = eq[k1].get(var(a, i), 0) - s1
            s2, k2 = T[i][a]
            eq[k2][var(a, j)] = eq[k2].get(var(a, j), 0) - s2
        rows.extend({c: Fraction(v) for c, v in e.items() if v} for e in eq)
    return d * d - rank_exact(rows, d * d)
