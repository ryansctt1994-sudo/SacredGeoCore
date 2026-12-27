"""A separate checker for the F4 certificate.  It imports nothing from this repository.

    python research/check_albert_f4.py [certificate.json]

It exits with 0 only if every step holds.  The certificate supplies an octonion table, 52 matrices and the
bracket of every two of them.  Nothing in it is trusted: see docs/ALBERT_F4.md for what is checked and why
that is enough.  Whole numbers only.
"""
import json
import sys
from pathlib import Path

DIM, SIZE, PRIME = 27, 52, 2_147_483_647
PLACE = {(0, 1): 3, (0, 2): 11, (1, 2): 19}              # where the 8 coordinates of an upper entry start


class Rejected(Exception):
    pass


def need(condition, why):
    if not condition:
        raise Rejected(why)


def whole(x, low, high):
    need(type(x) is int and low <= x <= high, "a number is missing, of the wrong kind or out of range")
    return x


def rank(rows):
    """Rank modulo PRIME, which is never more than the true rank."""
    pivots = {}
    for row in rows:
        row = {k: v % PRIME for k, v in enumerate(row) if v % PRIME}
        while row:
            k = max(row)
            if k not in pivots:
                scale = pow(row[k], PRIME - 2, PRIME)
                pivots[k] = {j: v * scale % PRIME for j, v in row.items()}
                break
            f = row[k]
            for j, v in pivots[k].items():
                row[j] = (row.get(j, 0) - f * v) % PRIME
                if not row[j]:
                    del row[j]
    return len(pivots)


def octonions(table):
    """Check that the table is an 8-dimensional composition algebra with unit e0.  By Hurwitz's theorem,
    over the real numbers that makes it the octonions, whatever sign convention was used."""
    need(isinstance(table, list) and len(table) == 8 and all(isinstance(r, list) and len(r) == 8 for r in table),
         "octonion table has the wrong shape")
    t = [[(whole(s, -1, 1), whole(k, 0, 7)) for s, k in row] for row in table]
    need(all(s for row in t for s, _ in row), "octonion table has a zero product")
    need(all(t[0][i] == (1, i) == t[i][0] for i in range(8)), "e0 is not the unit")
    dot = lambda p, q: p[0] * q[0] * (p[1] == q[1])
    for i in range(8):                                   # |xy| = |x||y| with every variable split up
        for j in range(8):
            for k in range(8):
                for m in range(8):
                    need(dot(t[i][k], t[j][m]) + dot(t[i][m], t[j][k]) == 2 * (i == j) * (k == m),
                         "lengths do not multiply")
    return t


def albert(t):
    """twice[i][j]: the 27 coordinates of XY + YX for basis matrices X and Y."""
    def matrix(i):
        if i < 3:
            return {(i, i): (1, 0)}
        (r, c), start = next(x for x in PLACE.items() if x[1] <= i < x[1] + 8)
        return {(r, c): (1, i - start), (c, r): (1 if i == start else -1, i - start)}

    def product(x, y, out):
        for (r, k), (s, u) in x.items():
            for (l, c), (z, w) in y.items():
                if k == l and r <= c:
                    sign, unit = t[u][w]
                    if r < c:
                        out[PLACE[r, c] + unit] += s * z * sign
                    elif unit == 0:                      # on the diagonal the other units cancel in XY + YX
                        out[r] += s * z * sign
        return out
    m = [matrix(i) for i in range(DIM)]
    return [[product(m[j], m[i], product(m[i], m[j], [0] * DIM)) for j in range(DIM)] for i in range(DIM)]


def matmul(a, b):
    out = []
    for row in a:
        line = [0] * len(b[0])
        for x, other in zip(row, b):
            if x:
                for k, y in enumerate(other):
                    if y:
                        line[k] += x * y
        out.append(line)
    return out


def leibniz(d, twice):
    """D(xy) = D(x)y + xD(y) on all pairs of basis elements."""
    act = lambda v: [sum(x * y for x, y in zip(row, v) if y) for row in d]
    for i in range(DIM):
        for j in range(i, DIM):
            right = [0] * DIM
            for a in range(DIM):
                for f, v in ((d[a][i], twice[a][j]), (d[a][j], twice[i][a])):
                    if f:
                        right = [x + f * y for x, y in zip(right, v)]
            if act(twice[i][j]) != right:
                return False
    return True


def equations(twice):
    """One row of 729 numbers for each linear condition on an unknown derivation."""
    for i in range(DIM):
        for j in range(i, DIM):
            for k in range(DIM):
                row = [0] * (DIM * DIM)
                for m in range(DIM):
                    row[k * DIM + m] += twice[i][j][m]
                    row[m * DIM + i] -= twice[m][j][k]
                    row[m * DIM + j] -= twice[i][m][k]
                yield row


def negative_definite(m):
    """Bareiss elimination: the leading minors must have signs -, +, -, + ..."""
    m, last = [row[:] for row in m], 1
    if any(m[i][j] != m[j][i] for i in range(len(m)) for j in range(i)):
        return False
    for k in range(len(m)):
        minor = m[k][k]
        if minor == 0 or (minor < 0) != (k % 2 == 0):
            return False
        for i in range(k + 1, len(m)):
            for j in range(k + 1, len(m)):
                m[i][j] = (m[i][j] * minor - m[i][k] * m[k][j]) // last
        last = minor
    return True


def check(certificate):
    """Raise Rejected unless the certificate proves the claim."""
    need(isinstance(certificate, dict) and set(certificate) == {"format", "octonions", "derivations", "twice_brackets"},
         "unexpected fields")
    need(certificate["format"] == "albert-f4-certificate/1", "unknown format")
    twice = albert(octonions(certificate["octonions"]))

    given = certificate["derivations"]
    need(isinstance(given, list) and len(given) == SIZE, "there must be 52 derivations")
    D = []
    for entries in given:
        d = [[0] * DIM for _ in range(DIM)]
        for r, c, v in entries:
            d[whole(r, 0, DIM - 1)][whole(c, 0, DIM - 1)] = whole(v, -1000, 1000)
        D.append(d)
    need(all(leibniz(d, twice) for d in D), "a matrix is not a derivation")
    need(rank([x for row in d for x in row] for d in D) == SIZE, "the derivations are not independent")
    need(DIM * DIM - rank(equations(twice)) == SIZE, "there may be more than 52 derivations")

    ad = [[[0] * SIZE for _ in range(SIZE)] for _ in range(SIZE)]        # ad[a][c][b], doubled
    brackets, seen = certificate["twice_brackets"], set()
    need(isinstance(brackets, list), "brackets are missing")
    for a, b, parts in brackets:
        need(whole(b, 0, SIZE - 1) < whole(a, 0, SIZE - 1) and (a, b) not in seen, "brackets are out of order")
        seen.add((a, b))
        for c, v in parts:
            c, v = whole(c, 0, SIZE - 1), whole(v, -10 ** 6, 10 ** 6)
            ad[a][c][b], ad[b][c][a] = v, -v
    for a in range(SIZE):
        for b in range(a):
            left, right = matmul(D[a], D[b]), matmul(D[b], D[a])
            total = [[2 * (y - x) for x, y in zip(p, q)] for p, q in zip(left, right)]
            for c in range(SIZE):
                v = ad[a][c][b]
                if v:
                    total = [[x + v * y for x, y in zip(p, q)] for p, q in zip(total, D[c])]
            need(not any(map(any, total)), "a bracket is wrong")

    turned = [[list(col) for col in zip(*m)] for m in ad]
    killing = [[sum(x * y for p, q in zip(ad[a], turned[b]) for x, y in zip(p, q) if x and y)
                for b in range(SIZE)] for a in range(SIZE)]
    need(negative_definite(killing), "the Killing form is not negative definite")
    mix = [[sum((a * a + 1) * ad[a][c][b] for a in range(SIZE)) for b in range(SIZE)] for c in range(SIZE)]
    need(SIZE - rank(mix) <= 4, "no element with a small enough centraliser was found")


def main(argv):
    path = Path(argv[0]) if argv else Path(__file__).resolve().parent / "results" / "albert_f4_certificate_v0.1.json"
    try:
        check(json.loads(path.read_text(encoding="utf-8")))
    except (Rejected, OSError, ValueError, TypeError, KeyError) as problem:
        print("REJECTED:", problem)
        return 1
    print("ACCEPTED: 52 derivations, closed, compact semisimple, rank at most 4. By the classification, compact f4.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
