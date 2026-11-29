"""Cayley-Dickson algebras over Q: R(1) -> C(2) -> H(4) -> O(8) -> S(16).

Doubling convention:  (a,b)(c,d) = (ac - d* b,  d a + b c*),   (a,b)* = (a*, -b).
Elements are tuples of Fractions of length 2^n; e_0 = 1.

Property checks are EXHAUSTIVE on basis elements via multilinearity, so a pass
is an exact finite verification (not sampling) and a failure comes with an
explicit counterexample:

* commutativity  (bilinear):          e_i e_j = e_j e_i
* associativity  (trilinear):         [e_i, e_j, e_k] = 0
* alternativity  (associator alternating, polarized):
      [e_i,e_i,e_k] = 0,  [e_i,e_j,e_k] + [e_j,e_i,e_k] = 0   (left)
      [e_k,e_i,e_i] = 0,  [e_k,e_i,e_j] + [e_k,e_j,e_i] = 0   (right)
* composition  N(xy) = N(x)N(y)  (biquadratic, fully polarized; char 0):
      <e_i e_k, e_j e_l> + <e_i e_l, e_j e_k> = 2 d_ij d_kl
"""
from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from itertools import product

NAMES = {0: "R", 1: "C", 2: "H", 3: "O", 4: "S"}


def zero(n):
    return (Fraction(0),) * (1 << n)


def basis(n, i):
    v = [Fraction(0)] * (1 << n)
    v[i] = Fraction(1)
    return tuple(v)


def add(x, y):
    return tuple(a + b for a, b in zip(x, y))


def sub(x, y):
    return tuple(a - b for a, b in zip(x, y))


def neg(x):
    return tuple(-a for a in x)


def scale(x, t):
    return tuple(a * t for a in x)


def conj(x):
    if len(x) == 1:
        return x
    h = len(x) // 2
    return conj(x[:h]) + neg(x[h:])


def mul(x, y):
    if len(x) == 1:
        return (x[0] * y[0],)
    h = len(x) // 2
    a, b, c, d = x[:h], x[h:], y[:h], y[h:]
    return sub(mul(a, c), mul(conj(d), b)) + add(mul(d, a), mul(b, conj(c)))


def norm(x):
    return sum(a * a for a in x)


def inner(x, y):
    return sum(a * b for a, b in zip(x, y))


def inverse(x):
    n = norm(x)
    if n == 0:
        raise ZeroDivisionError
    return scale(conj(x), 1 / n)


def assoc(x, y, z):
    return sub(mul(mul(x, y), z), mul(x, mul(y, z)))


@lru_cache(maxsize=None)
def table(n):
    """Structure constants: table[i][j] = e_i e_j as (sign, index)."""
    d = 1 << n
    out = []
    for i in range(d):
        row = []
        for j in range(d):
            p = mul(basis(n, i), basis(n, j))
            k = next(k for k, c in enumerate(p) if c != 0)
            row.append((int(p[k]), k))
        out.append(tuple(row))
    return tuple(out)


def _bmul(n, i, j):
    s, k = table(n)[i][j]
    return s, k


def _vec(n, terms):
    v = [Fraction(0)] * (1 << n)
    for s, k in terms:
        v[k] += s
    return tuple(v)


def _bassoc(n, i, j, k):
    s1, a = _bmul(n, i, j)
    s2, b = _bmul(n, a, k)
    s3, c = _bmul(n, j, k)
    s4, d = _bmul(n, i, c)
    return _vec(n, [(s1 * s2, b), (-s3 * s4, d)])


def is_zero(v):
    return all(c == 0 for c in v)


def check_commutative(n):
    d = 1 << n
    for i, j in product(range(d), repeat=2):
        if table(n)[i][j] != table(n)[j][i]:
            return False, {"x": f"e{i}", "y": f"e{j}"}
    return True, None


def check_associative(n):
    d = 1 << n
    for i, j, k in product(range(d), repeat=3):
        if not is_zero(_bassoc(n, i, j, k)):
            return False, {"x": f"e{i}", "y": f"e{j}", "z": f"e{k}"}
    return True, None


def check_alternative(n):
    d = 1 << n
    for i, k in product(range(d), repeat=2):
        if not is_zero(_bassoc(n, i, i, k)):
            return False, {"left": [f"e{i}", f"e{i}", f"e{k}"]}
        if not is_zero(_bassoc(n, k, i, i)):
            return False, {"right": [f"e{k}", f"e{i}", f"e{i}"]}
    for i, j, k in product(range(d), repeat=3):
        if not is_zero(add(_bassoc(n, i, j, k), _bassoc(n, j, i, k))):
            # polarized failure => some x = e_i + e_j has [x,x,e_k] != 0
            return False, {"x": f"e{i}+e{j}", "y": f"e{k}", "law": "(xx)y = x(xy)"}
        if not is_zero(add(_bassoc(n, k, i, j), _bassoc(n, k, j, i))):
            return False, {"x": f"e{i}+e{j}", "y": f"e{k}", "law": "(yx)x = y(xx)"}
    return True, None


def check_composition(n):
    d = 1 << n
    T = table(n)
    for i, j, k, l in product(range(d), repeat=4):
        s1, a = T[i][k]
        s2, b = T[j][l]
        s3, c = T[i][l]
        s4, e = T[j][k]
        lhs = (s1 * s2 if a == b else 0) + (s3 * s4 if c == e else 0)
        rhs = 2 if (i == j and k == l) else 0
        if lhs != rhs:
            return False, {"indices": [i, j, k, l]}
    return True, None


def find_zero_divisor(n):
    """Search x = e_i + e_j, y = e_k +/- e_l (i,k >= 1) with xy = 0.  None means none
    *of this form*; absence in general follows only from the composition property."""
    d = 1 << n
    for i in range(1, d):
        for j in range(i + 1, d):
            x = add(basis(n, i), basis(n, j))
            for k in range(1, d):
                for l in range(k + 1, d):
                    for s in (1, -1):
                        y = add(basis(n, k), scale(basis(n, l), s))
                        if is_zero(mul(x, y)):
                            return x, y
    return None


def fmt(v):
    terms = []
    for i, c in enumerate(v):
        if c:
            terms.append(f"{'+' if c > 0 else '-'}{'' if abs(c) == 1 else abs(c)}e{i}")
    return "".join(terms).lstrip("+") or "0"


def fano_lines():
    """Imaginary-unit triples {i,j,k} with e_i e_j = +/- e_k in O."""
    T = table(3)
    return sorted({tuple(sorted((i, j, T[i][j][1]))) for i in range(1, 8) for j in range(1, 8) if i != j})
