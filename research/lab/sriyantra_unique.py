"""Exactly one Sri Yantra meets Kulaichev's extra conditions, as read below.

    python -m research.lab.sriyantra_unique            # rerun the proof and print it
    python -m research.lab.sriyantra_unique --write    # rewrite the snapshot and SVG

On top of the 21 rules in sriyantra.py, four conditions:
  (a) triangles 3 and 7 are congruent;
  (b) the base corners of triangle 1 lie on the outer circle;
  (c) the base corners of triangle 9 lie on the outer circle;
  (d) the incircle of the innermost triangle is centred at the circle's centre.

docs/SRI_YANTRA_UNIQUE.md reduces them to two equations in two unknowns A, q
between 0 and 1.  This file proves they have exactly one common solution, using
interval arithmetic on integers: every rounding is outward, no floats are used
in the proof, and floats appear only in the SVG render.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction as F
from functools import lru_cache
from math import gcd, isqrt
from operator import add
from pathlib import Path
from struct import iter_unpack

from research.lab import gate, sriyantra as sy

RESEARCH = Path(__file__).resolve().parents[1]
RESULT = RESEARCH / "results" / "sriyantra_unique_v0.1.json"
RENDER = RESEARCH / "renders" / "sriyantra_unique.svg"

BITS = 200
UNIT = 1 << BITS


# ------------------------------------------------------------ interval arithmetic
class Interval:
    """[lo, hi] in units of 2^-BITS, rounded outward."""
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi

    @staticmethod
    def of(lo, hi=None):
        lo, hi = F(lo), F(lo if hi is None else hi)
        return Interval(lo.numerator * UNIT // lo.denominator, -(-hi.numerator * UNIT // hi.denominator))

    def __add__(self, o):
        o = _iv(o)
        return Interval(self.lo + o.lo, self.hi + o.hi)

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, o):
        o = _iv(o)
        return Interval(self.lo - o.hi, self.hi - o.lo)

    def __mul__(self, o):
        o = _iv(o)
        p = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return Interval(min(p) >> BITS, -(-max(p) >> BITS))

    def inverse(self):
        if self.lo <= 0 <= self.hi:
            raise ZeroDivisionError("interval contains zero")
        return Interval(UNIT * UNIT // self.hi, -(-UNIT * UNIT // self.lo))

    def __truediv__(self, o):
        return self * _iv(o).inverse()

    def sqrt(self):
        if self.lo < 0:
            raise ValueError("square root of a negative interval")
        return Interval(isqrt(self.lo * UNIT), isqrt(self.hi * UNIT) + 1)

    __radd__, __rmul__ = __add__, __mul__

    def __rsub__(self, o):
        return _iv(o) - self

    def __rtruediv__(self, o):
        return _iv(o) / self

    def has_zero(self):
        return self.lo <= 0 <= self.hi


def _iv(x):
    return x if isinstance(x, Interval) else Interval(x * UNIT, x * UNIT) if isinstance(x, int) else Interval.of(x)


class Dual:
    """A value with its derivatives in A and q (forward differentiation)."""
    __slots__ = ("v", "d")

    def __init__(self, v, d):
        self.v, self.d = _iv(v), tuple(map(_iv, d))

    def __add__(self, o):
        o = _dual(o)
        return Dual(self.v + o.v, [x + y for x, y in zip(self.d, o.d)])

    def __neg__(self):
        return Dual(-self.v, [-x for x in self.d])

    def __sub__(self, o):
        return self + -_dual(o)

    def __mul__(self, o):
        o = _dual(o)
        return Dual(self.v * o.v, [x * o.v + self.v * y for x, y in zip(self.d, o.d)])

    def sqrt(self):
        r = self.v.sqrt()
        return Dual(r, [x / (2 * r) for x in self.d])

    __radd__, __rmul__ = __add__, __mul__

    def __rsub__(self, o):
        return _dual(o) - self


def _dual(x):
    return x if isinstance(x, Dual) else Dual(x, (0, 0))


class Poly(dict):
    """A polynomial with integer coefficients: {exponents: coefficient}."""

    def _lift(self, x):
        return x if isinstance(x, Poly) else Poly({(0,) * len(next(iter(self))): x})

    def __add__(self, o):
        out = Poly(self)
        for k, v in self._lift(o).items():
            out[k] = out.get(k, 0) + v
        return Poly({k: v for k, v in out.items() if v} or self._lift(0))

    def __mul__(self, o):
        out = {}
        for k, v in self.items():
            for j, w in self._lift(o).items():
                key = tuple(map(add, k, j))
                out[key] = out.get(key, 0) + v * w
        return Poly({k: v for k, v in out.items() if v} or self._lift(0))

    def __sub__(self, o):
        return self + self._lift(o) * -1

    def __rsub__(self, o):
        return self._lift(o) - self

    __radd__, __rmul__ = __add__, __mul__


def variables(n):
    return tuple(Poly({tuple(int(i == j) for j in range(n)): 1}) for i in range(n))


# ------------------------------------------------------------ the two equations
def side_condition(A, q, b):
    """Increasing in each of A, q, b on (0,1); its root in b is called beta(A, q)."""
    return A * A * A * A * b * b * (1 + A * b * q) * (1 + A * b * q) - (1 - A * A * b) * (1 - b)


@lru_cache(maxsize=None)
def beta_bounds(A, q, steps):
    """Lower and upper bound for beta(A, q) at a point, by bisection with checked signs."""
    lo, hi, a, r = 0, UNIT, Interval.of(A), Interval.of(q)
    for _ in range(steps):
        mid = (lo + hi) // 2
        f = side_condition(a, r, Interval(mid, mid))
        if f.lo > 0:
            hi = mid
        elif f.hi < 0:
            lo = mid
        else:
            break
    return lo, hi


def beta(A, q, steps):
    """Enclosure over a box: beta decreases in A and in q."""
    return Interval(beta_bounds(A[1], q[1], steps)[0], beta_bounds(A[0], q[0], steps)[1])


def closing(A, q, mu, b):
    """E1: the nine triangles close up (rule 1,4,6)."""
    k = 1 - A * mu
    delta = q + A * k * k
    n = mu - b * (q + A * k)
    return (q + A * mu) * (delta + n) - (delta - A * q * n) * (1 + A * A * mu + 2 * A * q) * b


def centring(A, q, mu, b, root_A):
    """E2: condition (d)."""
    c, d = 1 - A, A * A * b * (1 + q)
    return ((mu - b + q * b) * (c * c + A * d * d).sqrt()
            - A * A * root_A * b * (1 - q) * (mu + b + q * b))


def values(A, q, steps):
    a, r = Interval.of(*A), Interval.of(*q)
    mu, b = beta(A, (F(0), F(0)), steps), beta(A, q, steps)
    return closing(a, r, mu, b), centring(a, r, mu, b, a.sqrt())


def jacobian(A, q, steps):
    a, r = Interval.of(*A), Interval.of(*q)

    def solved(box_q, along_q):
        """beta as a Dual, by implicit differentiation of side_condition."""
        b, y = beta(A, box_q, steps), Interval.of(*box_q)
        k, u, v = 1 + a * b * y, 1 - a * a * b, 1 - b
        a3 = a * a * a
        f_a = 4 * a3 * b * b * k * k + 2 * a3 * a * b * b * k * b * y + 2 * a * b * v
        f_q = 2 * a3 * a * b * b * k * a * b
        f_b = 2 * a3 * a * b * k * k + 2 * a3 * a * b * b * k * a * y + a * a * v + u
        return Dual(b, (-f_a / f_b, -f_q / f_b if along_q else 0))
    dA, dq = Dual(a, (1, 0)), Dual(r, (0, 1))
    mu, b = solved((F(0), F(0)), False), solved(q, True)
    return closing(dA, dq, mu, b).d, centring(dA, dq, mu, b, dA.sqrt()).d


# ------------------------------------------------------------ the proof
CORNER = F(1, 16)
BOX = ((F(574, 1024), F(579, 1024)), (F(476, 1024), F(481, 1024)))


def some_equation_fails(A, q):
    """True if E1 or E2 is proved to have no zero on the rectangle."""
    steps = 10 + (A[1] - A[0]).denominator.bit_length() + (q[1] - q[0]).denominator.bit_length()
    if not all(f.has_zero() for f in values(A, q, steps)):
        return True
    if A[0] == 0:
        return False
    # Mean value form: f(middle) + slope * (distance from the middle).
    mid = [(s[0] + s[1]) / 2 for s in (A, q)]
    centre = values((mid[0],) * 2, (mid[1],) * 2, 2 * steps)
    try:
        slopes = jacobian(A, q, steps)
    except ZeroDivisionError:
        return False
    da, dq = (Interval.of(s[0] - m, s[1] - m) for s, m in zip((A, q), mid))
    return not all((f + g[0] * da + g[1] * dq).has_zero() for f, g in zip(centre, slopes))


def corner_lemma(eps=CORNER):
    """E1 > 0 for 0 < A, q <= eps.

    There beta = 1 - A^4 b and mu = 1 - A^4 c with 0 <= b, c <= 2.  Expand E1 as a
    polynomial in A, q, b, c.  Every term has a factor A, and E1/A = A*P + q*R, where
    P and R are a positive constant plus terms too small to matter."""
    top = eps ** 2
    if (1 + top) ** 2 / (1 - top) > 2:
        return False

    A, q, b, c = variables(4)
    a4 = A * A * A * A
    terms = {k: v for k, v in closing(A, q, 1 - a4 * c, 1 - a4 * b).items() if v}
    if any(k[0] == 0 for k in terms):
        return False
    parts = {"A": [0, 0], "q": [0, 0]}
    for (i, j, k, l), v in terms.items():
        i -= 1
        name, i, j = ("A", i - 1, j) if i else ("q", i, j - 1)
        if j < 0:
            return False
        if i == j == k == l == 0:
            parts[name][0] += v
        else:
            parts[name][1] += abs(v) * eps ** (i + j) * 2 ** (k + l)
    return all(constant > rest for constant, rest in parts.values())


def exclude_everything_else(limit=20000):
    """Cover the unit square outside CORNER x CORNER and BOX by rectangles on each of
    which E1 or E2 has no zero.  Returns how many rectangles that took."""
    todo, used = [((F(0), F(1)), (F(0), F(1)))], 0
    while todo:
        A, q = todo.pop()
        if A[1] <= CORNER and q[1] <= CORNER:
            continue
        if all(o[0] <= i[0] and i[1] <= o[1] for o, i in zip(BOX, (A, q))):
            continue
        used += 1
        if used > limit:
            raise RuntimeError("too many rectangles")
        if some_equation_fails(A, q):
            continue
        half = lambda s: ((s[0], (s[0] + s[1]) / 2), ((s[0] + s[1]) / 2, s[1]))
        todo += [(x, y) for x in half(A) for y in half(q)]
    return used


def newton(box, steps):
    """Krawczyk operator.  If the image is strictly inside the box, the box holds
    exactly one common zero, and the zero lies in the image."""
    mid = [(s[0] + s[1]) / 2 for s in box]
    f = values((mid[0],) * 2, (mid[1],) * 2, steps)
    J = jacobian(*box, steps)
    c = [[F(x.lo + x.hi, 2 * UNIT) for x in row] for row in J]
    det = c[0][0] * c[1][1] - c[0][1] * c[1][0]
    Y = [[c[1][1] / det, -c[0][1] / det], [-c[1][0] / det, c[0][0] / det]]
    out = []
    for i in range(2):
        z = Interval.of(mid[i]) - Y[i][0] * f[0] - Y[i][1] * f[1]
        for j in range(2):
            r = int(i == j) - (Y[i][0] * J[0][j] + Y[i][1] * J[1][j])
            z = z + r * (Interval.of(*box[j]) - mid[j])
        out.append((F(z.lo, UNIT), F(z.hi, UNIT)))
    return tuple(out)


def solve():
    """The certified solution box, or None if the certificate fails."""
    box, certified = BOX, False
    for _ in range(12):
        image = newton(box, BITS)
        if not certified:
            if not all(b[0] < i[0] and i[1] < b[1] for b, i in zip(box, image)):
                return None
            certified = True
        box = tuple((max(b[0], i[0]), min(b[1], i[1])) for b, i in zip(box, image))
    return box


# ------------------------------------------------------------ the degree
# The solution is described by z > 1 with A^2 z^2 - (1-A^2) z - A^2 = 0, that is
# A^2 = z/(z^2+z-1).  POLYNOMIAL (in the snapshot) is claimed to have z as a root.
JUNK = (155, 172, 197, 17)   # powers of z, z-1, z+1, z^2+z-1 split off below
MODULUS = (1 << 960) - 2117   # prime, though the proof only needs what it checks
SMALL_PRIME = 419


def _divide_out(poly, var, power, rest):
    """Divide by x^power - rest as often as it goes exactly (x = variable number var)."""
    while True:
        left, quotient = Poly(poly), {}
        while left:
            lead = max(left, key=lambda k: k[var])
            if lead[var] < power:
                return poly
            v = left.pop(lead)
            down = tuple(e - power * (i == var) for i, e in enumerate(lead))
            quotient[down] = quotient.get(down, 0) + v
            for k, c in rest.items():
                key = tuple(map(add, down, k))
                left[key] = left.get(key, 0) + v * c
                if not left[key]:
                    del left[key]
        poly = Poly(quotient)


def cleared_pair():
    """E1 = 0 and E2 = 0 squared, as polynomials in (y, z, A), before cancelling.

    y > 1 gives beta = (y^2-1)/(y^2-A^2) and q; z does the same for mu, where q = 0."""
    y, z, A = variables(3)
    A2 = A * A
    A3, A4 = A2 * A, A2 * A2
    U, V, W = y * y - 1, y * y - A2, y * (1 - A2) - A2 * (y * y - 1)
    Z, M = z * z - A2, z * z - 1             # mu = M/Z
    K = Z - A * M                            # 1 - A mu = K/Z
    WV, UU = W * V, U * U
    first = ((WV * Z + A4 * M * UU)
             * (WV * V * Z * Z + A4 * K * K * UU * V + A3 * M * Z * UU * V - WV * U * Z * Z - A4 * K * Z * UU * U))
    second = ((A3 * WV * U * Z * Z + A4 * A3 * K * K * UU * U
               - A * (A3 * M * Z * WV * U - W * WV * Z * Z - A4 * K * Z * W * UU))
              * (A3 * (Z + A2 * M) * UU + 2 * A * WV * Z))
    e1 = A3 * first - second
    s = A3 * UU + WV
    lhs = A3 * M * U * V - (A3 * UU - WV) * Z
    rhs = A3 * M * U * V + s * Z
    c = 1 - A
    e2 = (lhs * lhs * (c * c * A * U * U * V * V + s * s)
          - (A3 * UU - WV) * (A3 * UU - WV) * rhs * rhs)
    return e1, e2


def polynomial_pair():
    """cleared_pair without the factors A, 1-A, 1+A, y^2-1, y^2-A^2 and z^2-A^2,
    none of which vanishes when 0 < A < 1 < y, z."""
    one, pair = Poly({(0, 0, 0): 1}), []
    for e in cleared_pair():
        for var, power, rest in ((2, 1, {}), (0, 2, {(0, 0, 2): 1}), (0, 2, one), (1, 2, {(0, 0, 2): 1}),
                                 (2, 1, one), (2, 1, {(0, 0, 0): -1})):
            e = _divide_out(e, var, power, rest)
        pair.append(e)
    return pair


def _resultant(f, g, p):
    """Resultant of two polynomials (lists, constant term first) modulo p."""
    out = 1
    while len(g) > 1:
        inverse, n = pow(g[-1], -1, p), len(g) - 1
        r = list(f)
        while len(r) > n:
            c = r.pop() * inverse % p
            if c:
                at = len(r) - n
                for i in range(n):
                    r[at + i] = (r[at + i] - c * g[i]) % p
        while r and not r[-1]:
            r.pop()
        if not r:
            return 0
        m, k = len(f) - 1, len(r) - 1
        out = out * pow(g[-1], m - k, p) * (-1 if m * n % 2 else 1) % p
        f, g = g, r
    return out * pow(g[0], len(f) - 1, p) % p


def _maybe_square(n, p):
    """Jacobi symbol (n/p) == 1: a quick filter before taking a square root."""
    sign = 1
    while n:
        while n % 2 == 0:
            n //= 2
            sign = -sign if p % 8 in (3, 5) else sign
        n, p = p, n
        sign = -sign if n % 4 == p % 4 == 3 else sign
        n %= p
    return p == 1 and sign == 1


def degree_identity(poly, p=MODULUS):
    """Prove that eliminating y and A from the pair leaves exactly
    constant * z^155 (z-1)^172 (z+1)^197 (z^2+z-1)^17 * poly(z).

    Both sides are integer polynomials.  They are compared at more points than their
    degree, modulo a number larger than any possible difference of coefficients."""
    pair = polynomial_pair()
    deg = [[max(k[i] for k in e) for i in range(3)] for e in pair]
    if deg[0][0] != deg[1][0]:
        return False
    n = deg[0][0]
    half = n * (deg[0][2] + deg[1][2])       # largest power of A^2 after pairing A with -A
    top = 2 * n * (deg[0][1] + deg[1][1]) + 2 * half
    size = 1
    for e in pair:
        size *= sum(map(abs, e.values())) ** (2 * n)
    size *= 3 ** half
    i, j, k, l = JUNK
    other = 2 ** (j + k) * 3 ** l * sum(map(abs, poly))
    if i + j + k + 2 * l + len(poly) - 1 > top:
        return False
    tables = []
    for e in pair:
        rows = [{} for _ in range(n + 1)]
        for (a, b, c), v in e.items():
            rows[a].setdefault(c, []).append((b, v))
        tables.append(rows)
    constant, seen, t = None, 0, 1
    while seen <= top:
        t += 1
        d = t * t + t - 1
        if not _maybe_square(t * d, p):
            continue
        root = pow(t * d, (p + 1) // 4, p) * pow(d, -1, p) % p
        if (root * root * d - t) % p:
            continue
        powers = [t ** e for e in range(max(deg[0][1], deg[1][1]) + 1)]
        value = pow(d, half, p)
        for a in (root, p - root):
            up = [1]
            for _ in range(max(deg[0][2], deg[1][2])):
                up.append(up[-1] * a % p)
            f, g = ([sum(sum(v * powers[b] for b, v in cell) * up[c] for c, cell in row.items()) % p
                     for row in rows] for rows in tables)
            if not f[-1] or not g[-1]:
                raise ArithmeticError("leading coefficient vanishes; choose another modulus")
            value = value * _resultant(f, g, p) % p
        right = (pow(t, i, p) * pow(t - 1, j, p) * pow(t + 1, k, p) * pow(d, l, p)
                 * sum(v * t ** e for e, v in enumerate(poly))) % p
        if constant is None:
            constant = value * pow(right, -1, p) % p
            constant = min(constant, constant - p, key=abs)
            if constant == 0 or size + abs(constant) * other >= p:
                return False
        if (value - constant * right) % p:
            return False
        seen += 1
    return gcd(p, _small_factorial(t)) == 1


def _small_factorial(n):
    out = 1
    for i in range(2, n + 1):
        out *= i
    return out


def irreducible_mod(poly, p):
    """Rabin's test: is poly irreducible over the field with p elements?"""
    n = len(poly) - 1
    if poly[-1] % p == 0:
        return False
    lead = pow(poly[-1], -1, p)
    f = [c * lead % p for c in poly]
    if n * p * p + p >= 1 << 32:
        raise ValueError("prime too large for 32-bit slots")
    pack = lambda v: int.from_bytes(b"".join(c.to_bytes(4, "little") for c in v), "little")
    unpack = lambda x, m: [c % p for (c,) in iter_unpack("<I", x.to_bytes(4 * m, "little"))]
    row, high = [-c % p for c in f[:n]], []
    for _ in range(n - 1):                    # x^n, x^(n+1), ... reduced
        high.append(pack(row))
        carry = row[-1]
        row = [(a - carry * b) % p for a, b in zip([0] + row[:-1], f)]

    def times(a, b):
        c = unpack(pack(a) * pack(b), 2 * n)
        return unpack(pack(c[:n]) + sum(v * h for v, h in zip(c[n:], high)), n)
    x = [0, 1] + [0] * (n - 2)
    g = x
    for bit in bin(p)[3:]:
        g = times(g, g)
        if bit == "1":
            g = times(g, x)
    images, h = [], [1] + [0] * (n - 1)
    for _ in range(n):                        # images of 1, x, x^2, ... under c -> c^p
        images.append(pack(h))
        h = times(h, g)
    stops = {n // r for r in range(2, n + 1) if n % r == 0 and all(r % s for s in range(2, r))}
    h = x
    for step in range(1, n + 1):
        h = unpack(sum(v * im for v, im in zip(h, images)), n)
        if step in stops:
            a, b = f, [(u - v) % p for u, v in zip(h, x)]
            while any(b):
                while not b[-1]:
                    b = b[:-1]
                inverse = pow(b[-1], -1, p)
                a = list(a)
                while len(a) >= len(b):
                    c, at = a[-1] * inverse % p, len(a) - len(b)
                    for i, v in enumerate(b):
                        a[at + i] = (a[at + i] - c * v) % p
                    a.pop()
                a, b = b, a
            if len(a) > 1:
                return False
    return h == x


# ------------------------------------------------------------ the diagram
def enclosure(box):
    """The nine triangles as certified intervals around the solution."""
    A, q = (Interval.of(*side) for side in box)
    mu, b = beta(box[0], (F(0), F(0)), BITS), beta(*box, BITS)
    k = 1 - A * mu
    s = A * A * (mu - b * (q + A * k)) / (q + A * k * k)
    return sy.build(A, A * mu, A / q, s, 1 / A.sqrt())


def middle(x):
    return F(x.lo + x.hi, 2 * UNIT) if isinstance(x, Interval) else x


def diagram(box):
    """The same triangles as rational numbers, good to more than 45 places."""
    return {i: tuple(map(middle, t)) for i, t in enclosure(box).items()}


def conditions(tri):
    """How far (a)-(d) are from holding, measured on the finished triangles."""
    corner = lambda i: tri[i][2] ** 2 - tri[i][1] * (1 - tri[i][1])
    apex, base, half = tri[1]
    slope = half / (apex - base)
    to_side = (slope * (apex - F(1, 2))) ** 2 / (1 + slope ** 2)
    return {
        "a": max(abs(tri[3][2] - tri[7][2]), abs(1 - tri[3][1] - tri[7][1])),
        "b": abs(corner(1)), "c": abs(corner(9)),
        "d": abs((F(1, 2) - tri[5][1]) ** 2 - to_side),
    }


def root_bracket(box):
    """z, enclosed in an interval, from the certified A."""
    a2 = Interval.of(*box[0]) * Interval.of(*box[0])
    z = ((1 - a2) + ((1 - a2) * (1 - a2) + 4 * a2 * a2).sqrt()) / (2 * a2)
    return F(z.lo, UNIT), F(z.hi, UNIT)


def polynomial():
    return [int(c) for c in json.loads(RESULT.read_text(encoding="utf-8"))["polynomial_constant_term_first"]]


def decimals(x, places=40):
    n = round(x * 10 ** places)
    return f"{n // 10 ** places}.{n % 10 ** places:0{places}d}"


def run(poly=None):
    poly = polynomial() if poly is None else poly
    box = solve()
    exact, tri = enclosure(box), diagram(box)
    tiny = F(1, 10 ** 45)
    widest = max(F(v.hi - v.lo, UNIT) for t in exact.values() for v in t if isinstance(v, Interval))
    overshoot = exact[5][2] - sy.leg(exact[4], exact[5][1])
    lo, hi = root_bracket(box)
    at = lambda x: sum(c * x ** i for i, c in enumerate(poly))
    rules = [abs(sy.leg(tri[i], tri[j][1]) - sy.leg(tri[k], tri[j][1])) for i, j, k in sy.CONCURRENT]
    rules += [abs(tri[i][0] - tri[j][1]) for i, j in sy.APEX_ON_BASE]
    rules += [abs(tri[i][2] ** 2 - tri[i][1] * (1 - tri[i][1])) for i in sy.INSCRIBED]
    bases = [Interval.of(0)] + [_iv(exact[i][1]) for i in range(1, 10)] + [Interval.of(1)]
    apex, base, half = tri[1]
    rectangles = exclude_everything_else()
    checks = {
        "corner_has_no_solution": corner_lemma(),
        "rest_of_square_has_no_solution": rectangles > 0,
        "last_box_has_exactly_one": box is not None,
        "all_21_rules_to_45_places": max(rules) < tiny,
        "extra_conditions_to_45_places": max(conditions(tri).values()) < tiny,
        "coordinates_certified_to_45_places": widest < tiny,
        "bases_in_order": all(a.hi < b.lo for a, b in zip(bases, bases[1:])),
        "triangle_5_pokes_out_of_triangle_4": overshoot.lo > 0,
        "pattern_is_41_triangles_and_4_quadrilaterals": sy.small_regions(tri, places=30)[0] == {3: 41, 4: 4},
        "polynomial_changes_sign_at_the_solution": at(lo) * at(hi) < 0 and hi - lo < tiny,
        "polynomial_identity": degree_identity(poly),
        "polynomial_irreducible": irreducible_mod(poly, SMALL_PRIME),
        "degree_is_not_a_power_of_two": (len(poly) - 1) & (len(poly) - 2) != 0,
    }
    return {
        "object_id": "LAB.SRIYANTRA.UNIQUE",
        "version": "0.1",
        "standing": "RESEARCH_SNAPSHOT_NOT_A_RECEIPT",
        "claim_type": "MATH",
        "conditions": "Chiodo 2021 rules (i)-(iii), plus (a)-(d) of footnote 19 with (b) and (c) read as base corners on the circle",
        "solution": {"A": decimals((box[0][0] + box[0][1]) / 2), "q": decimals((box[1][0] + box[1][1]) / 2)},
        "triangles_apex_base_halfwidth": {str(i): [decimals(v) for v in t] for i, t in tri.items()},
        "triangle_5_overshoot": decimals(middle(overshoot)),
        "innermost_triangle_side_slope": decimals((apex - base) / half),
        "rectangles_used": rectangles,
        "degree": len(poly) - 1,
        "irreducible_modulo": SMALL_PRIME,
        "polynomial_constant_term_first": [str(c) for c in poly],
        "checks": checks,
        "status": "PASS" if all(checks.values()) else "FAIL",
        "does_not_establish": [
            "that Kulaichev meant conditions (b) and (c) this way; the 1984 paper was not read",
            "uniqueness under any other list of conditions",
            "that this diagram is traditional, or more correct than others",
            "novelty",
            "any theological or physical claim",
            "independent reproduction (R2)",
        ],
    }


def svg():
    box = solve()
    tri = diagram(box)
    size, cx, top = 640, 380, 60
    px = lambda x, y: f"{cx + size * float(y):.2f} {top + size * float(x):.2f}"
    path = "".join(f"M{px(a, 0)}L{px(b, h)}L{px(b, -h)}Z" for a, b, h in tri.values())
    text = lambda y, s, n, c="#22364a": (
        f'<text x="{cx}" y="{y}" text-anchor="middle" font-size="{n}" fill="{c}">{s}</text>')
    inner = size * float(F(1, 2) - tri[5][1])
    return "\n".join((
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 780" width="760" height="780" '
        'font-family="Georgia, serif">',
        "<title>The one Sri Yantra meeting the extra conditions</title>",
        '<rect width="100%" height="100%" fill="#fbf8f1"/>',
        text(34, "The one Sri Yantra that meets the extra conditions", 20),
        f'<circle cx="{cx}" cy="{top + size // 2}" r="{size // 2}" fill="#eef3f6" stroke="#22364a" stroke-width="2"/>',
        f'<path d="{path}" fill="#2f5d7c" fill-opacity="0.85" fill-rule="evenodd"/>',
        f'<path d="{path}" fill="none" stroke="#22364a" stroke-width="1.3" stroke-linejoin="round"/>',
        f'<circle cx="{cx}" cy="{top + size // 2}" r="{inner:.2f}" fill="none" stroke="#f2c14e" stroke-width="2"/>',
        f'<circle cx="{cx}" cy="{top + size // 2}" r="2.5" fill="#f2c14e"/>',
        text(732, "Eight corners and both tips on the circle; the gold circle shares its centre.", 14),
        text(756, "Float drawing of a certified solution. Not evidence.", 11, "#8a8172"),
        "</svg>")) + "\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--write"]):
        print(__doc__)
        return 2
    doc = run()

    def save():
        RESULT.write_text(sy.dumps(doc), encoding="utf-8")
        RENDER.write_text(svg(), encoding="utf-8")
    return gate.finish(sy.dumps(doc), gate.not_pass(doc), save if argv else None)


if __name__ == "__main__":
    raise SystemExit(main())
