"""The symmetries of the Albert algebra are the compact Lie algebra f4: an exact check.

    python -m research.lab.albert_f4            # recompute and print (a few seconds)
    python -m research.lab.albert_f4 --write    # rewrite the snapshot and the certificate

The Albert algebra is the 27-dimensional space of 3 x 3 Hermitian octonion matrices with the
product (XY + YX)/2.  Whole numbers and fractions only.  The argument is in docs/ALBERT_F4.md.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from research.lab import gate, sriyantra as sy
from smc.exceptional.cayley_dickson import table

RESULT = Path(__file__).resolve().parents[1] / "results" / "albert_f4_v0.1.json"
CERTIFICATE = RESULT.with_name("albert_f4_certificate_v0.1.json")
DIM, PRIME = 27, 1_000_003
PLACES = ((0, 1), (0, 2), (1, 2))


# Matrices are sparse: {(row, column): value}, without zeros.
def tidy(m):
    return {k: v for k, v in m.items() if v}


def times(a, b):
    rows, out = {}, {}
    for (j, k), y in b.items():
        rows.setdefault(j, []).append((k, y))
    for (i, j), x in a.items():
        for k, y in rows.get(j, ()):
            out[i, k] = out.get((i, k), 0) + x * y
    return tidy(out)


def bracket(a, b):
    out = times(a, b)
    for k, v in times(b, a).items():
        out[k] = out.get(k, 0) - v
    return tidy(out)


def hermitian(i):
    """Basis matrix i as [(row, column, octonion unit, sign)]: 3 diagonal ones, then 8 for each place."""
    if i < 3:
        return [(i, i, 0, 1)]
    (r, c), unit = PLACES[(i - 3) // 8], (i - 3) % 8
    return [(r, c, unit, 1), (c, r, unit, -1 if unit else 1)]


@lru_cache(maxsize=None)
def multiplications():
    """L[i]: the matrix of X -> e_i X + X e_i, twice the Jordan product."""
    octonion, out = table(3), []
    for i in range(DIM):
        m = {}
        for j in range(DIM):
            for a, b in ((i, j), (j, i)):
                for r, k, u, s in hermitian(a):
                    for l, c, w, t in hermitian(b):
                        sign, unit = octonion[u][w]
                        if k == l and (r < c or (r == c and unit == 0)):
                            row = r if r == c else 3 + 8 * PLACES.index((r, c)) + unit
                            m[row, j] = m.get((row, j), 0) + s * t * sign
        out.append(tidy(m))
    return out


class Echelon:
    """Independent rows modulo a prime.  Rows independent modulo a prime are independent over Q."""
    def __init__(self):
        self.rows = {}

    def add(self, row):
        row = {k: v % PRIME for k, v in row.items() if v % PRIME}
        while row:
            lead = min(row)
            if lead not in self.rows:
                inverse = pow(row[lead], -1, PRIME)
                self.rows[lead] = {k: v * inverse % PRIME for k, v in row.items()}
                return True
            f = row[lead]
            for k, v in self.rows[lead].items():
                x = (row.get(k, 0) - f * v) % PRIME
                if x:
                    row[k] = x
                else:
                    row.pop(k, None)
        return False


def most_derivations():
    """An upper bound for the dimension of all D with D(xy) = D(x)y + xD(y)."""
    L, found = multiplications(), Echelon()
    column = [[[] for _ in range(DIM)] for _ in range(DIM)]          # column[i][j]: e_i e_j as [(k, value)]
    for i in range(DIM):
        for (k, j), v in L[i].items():
            column[i][j].append((k, v))
    for i in range(DIM):
        for j in range(i, DIM):
            rows = [{} for _ in range(DIM)]                          # the unknown D[a, b] has number a * DIM + b
            def put(k, a, b, v):
                rows[k][a * DIM + b] = rows[k].get(a * DIM + b, 0) + v
            for m, v in column[i][j]:
                for a in range(DIM):
                    put(a, a, m, v)
            for a in range(DIM):
                for k, v in column[a][j]:
                    put(k, a, i, -v)
                for k, v in column[i][a]:
                    put(k, a, j, -v)
            for row in rows:
                found.add(row)
    return DIM * DIM - len(found.rows)


def is_derivation(d):
    """D(e_i x) = D(e_i) x + e_i D(x), that is [D, L_i] = sum of D[a, i] L_a, for every i."""
    L = multiplications()
    for i in range(DIM):
        right = {}
        for (a, k), v in d.items():
            if k == i:
                for key, x in L[a].items():
                    right[key] = right.get(key, 0) + v * x
        if bracket(d, L[i]) != tidy(right):
            return False
    return True


@lru_cache(maxsize=None)
def basis():
    """Independent derivations, all of the form [L_a, L_b]."""
    L, found, out = multiplications(), Echelon(), []
    for a in range(DIM):
        for b in range(a):
            d = bracket(L[a], L[b])
            if found.add({i * DIM + j: v for (i, j), v in d.items()}):
                out.append(d)
    return out


@lru_cache(maxsize=None)
def structure():
    """ad[a][c, b]: the part of basis element c in [a, b].  Exact; fails if the bracket leaves the space."""
    D = basis()
    n, rows = len(D), []
    for a, d in enumerate(D):                                        # reduced rows, remembering how they were made
        row, how = {k: Fraction(v) for k, v in d.items()}, {a: Fraction(1)}
        for lead, r, h in rows:
            f = row.get(lead, 0)
            if f:
                row = tidy({k: row.get(k, 0) - f * r.get(k, 0) for k in row.keys() | r.keys()})
                how = tidy({k: how.get(k, 0) - f * h.get(k, 0) for k in how.keys() | h.keys()})
        lead = min(row)
        rows.append((lead, {k: v / row[lead] for k, v in row.items()}, {k: v / row[lead] for k, v in how.items()}))
    ad = [{} for _ in D]
    for a in range(n):
        for b in range(a):
            rest, answer = bracket(D[a], D[b]), {}
            for lead, r, h in rows:
                f = rest.get(lead, 0)
                if f:
                    rest = tidy({k: rest.get(k, 0) - f * r.get(k, 0) for k in rest.keys() | r.keys()})
                    for c, v in h.items():
                        answer[c] = answer.get(c, 0) + f * v
            if rest:
                raise ArithmeticError("the bracket of two derivations left the space")
            for c, v in tidy(answer).items():
                ad[a][c, b], ad[b][c, a] = v, -v
    return ad


def killing():
    """The Killing form: trace(ad a . ad b)."""
    ad = structure()
    return [[sum(v * y.get((j, i), 0) for (i, j), v in x.items()) for y in ad] for x in ad]


def pivots(matrix):
    """Exact symmetric elimination without row swaps.  All negative means negative definite."""
    m, out = [[Fraction(x) for x in row] for row in matrix], []
    for i, row in enumerate(m):
        out.append(row[i])
        if not row[i]:
            break
        for r in range(i + 1, len(m)):
            f = m[r][i] / row[i]
            if f:
                m[r] = [x - f * y for x, y in zip(m[r], row)]
    return out


def centraliser(weights):
    """An upper bound for the dimension of everything that commutes with sum of weights[a] * basis[a]."""
    ad, rows, found = structure(), {}, Echelon()
    for w, m in zip(weights, ad):
        for (i, j), v in m.items():
            v = Fraction(v)
            rows.setdefault(i, {})
            rows[i][j] = (rows[i].get(j, 0) + w * v.numerator * pow(v.denominator, -1, PRIME)) % PRIME
    for row in rows.values():
        found.add(row)
    return len(ad) - len(found.rows)


def run():
    D = basis()
    signs = pivots(killing())
    return {
        "standing": "RESEARCH_SNAPSHOT_NOT_A_RECEIPT",
        "derivations": {"independent ones found": len(D), "all of them obey the product rule": all(map(is_derivation, D)),
                        "at most": most_derivations()},
        "killing form": {"negative pivots": sum(p < 0 for p in signs), "of": len(D)},
        "commuting with one element, at most": centraliser(range(1, len(D) + 1)),
        "does_not_establish": ["novelty", "independent reproduction", "anything about physics"],
    }


def problems(doc):
    """Every step of the argument, as a condition."""
    d, k = doc["derivations"], doc["killing form"]
    return gate.unmet({
        "52 independent derivations": d["independent ones found"] == 52,
        "no more than 52": d["at most"] == 52,
        "the product rule": d["all of them obey the product rule"],
        "negative definite Killing form": k["negative pivots"] == k["of"] == 52,
        "rank at most 4": doc["commuting with one element, at most"] <= 4})


def certificate():
    """Everything research/check_albert_f4.py needs to confirm the result without this program."""
    flat = lambda m: [[r, c, v] for (r, c), v in sorted(m.items())]
    ad, brackets = structure(), []
    for a in range(len(ad)):
        parts = {}
        for (c, b), v in sorted(ad[a].items()):
            if b < a:
                if (2 * v) != int(2 * v):
                    raise ArithmeticError("a structure constant is not a multiple of 1/2")
                parts.setdefault(b, []).append([c, int(2 * v)])
        brackets += [[a, b, p] for b, p in sorted(parts.items())]
    return {"format": "albert-f4-certificate/1", "octonions": [[list(x) for x in row] for row in table(3)],
            "derivations": [flat(d) for d in basis()], "twice_brackets": brackets}


def certificate_text():
    return json.dumps(certificate(), sort_keys=True, separators=(",", ":")) + "\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--write"]):
        print(__doc__)
        return 2
    doc = run()

    def save():
        RESULT.write_text(sy.dumps(doc), encoding="utf-8")
        CERTIFICATE.write_text(certificate_text(), encoding="utf-8")
    return gate.finish(sy.dumps(doc), problems(doc), save if argv else None)


if __name__ == "__main__":
    raise SystemExit(main())
