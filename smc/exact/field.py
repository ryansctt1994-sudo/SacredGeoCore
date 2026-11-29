"""L0 - Exact algebra: Q and towers of real quadratic extensions.

A ``QuadField`` is K = F(sqrt(r)) where F is Q or another QuadField, r is in F,
r > 0 under the chosen real embedding, and r is not a square in F.  Every
element is a + b*sqrt(r) with a, b in F.  The real embedding takes sqrt(r) to
the *positive* real root, so every element has an exact, decidable sign.

Nothing here uses floating point except ``approx`` (rendering / display only).
"""
from __future__ import annotations

from fractions import Fraction
from math import isqrt, sqrt
from typing import Any


class RationalField:
    """Q, represented by ``fractions.Fraction``."""

    name = "Q"
    depth = 0

    def coerce(self, x: Any) -> Fraction:
        if isinstance(x, Fraction):
            return x
        if isinstance(x, int):
            return Fraction(x)
        if isinstance(x, str):
            return Fraction(x)
        raise TypeError(f"cannot coerce {type(x).__name__} into Q (floats are forbidden)")

    def zero(self) -> Fraction:
        return Fraction(0)

    def one(self) -> Fraction:
        return Fraction(1)

    @staticmethod
    def sign(x: Fraction) -> int:
        return (x > 0) - (x < 0)

    @staticmethod
    def approx(x: Fraction) -> float:
        return float(x)

    @staticmethod
    def is_square(x: Fraction) -> bool:
        if x < 0:
            return False
        n, d = x.numerator, x.denominator
        return isqrt(n) ** 2 == n and isqrt(d) ** 2 == d

    @staticmethod
    def to_json(x: Fraction) -> str:
        return f"{x.numerator}/{x.denominator}" if x.denominator != 1 else str(x.numerator)


QQ = RationalField()


class QuadField:
    """K = base(sqrt(r)), real embedding with sqrt(r) > 0."""

    def __init__(self, base, r, name: str):
        self.base = base
        self.r = base.coerce(r)
        self.name = name
        self.depth = base.depth + 1
        if base.sign(self.r) <= 0:
            raise ValueError("radicand must be positive in the real embedding")
        if base is QQ and QQ.is_square(self.r):
            raise ValueError("radicand is a rational square; extension would be trivial")

    # constructors -------------------------------------------------------
    def __call__(self, a=0, b=0) -> "QElt":
        return QElt(self, self.base.coerce(a), self.base.coerce(b))

    def coerce(self, x: Any) -> "QElt":
        if isinstance(x, QElt):
            if x.field is self:
                return x
            # element of a subfield in the tower
            return QElt(self, self.base.coerce(x), self.base.zero())
        return QElt(self, self.base.coerce(x), self.base.zero())

    def zero(self) -> "QElt":
        return self(0, 0)

    def one(self) -> "QElt":
        return self(1, 0)

    @property
    def gen(self) -> "QElt":
        """sqrt(r), the positive root."""
        return self(0, 1)

    # field-level helpers used by the recursive tower -------------------
    @staticmethod
    def sign(x: "QElt") -> int:
        return x.sign()

    @staticmethod
    def approx(x: "QElt") -> float:
        return x.approx()

    @staticmethod
    def to_json(x: "QElt"):
        return x.to_json()

    def __repr__(self) -> str:
        return f"QuadField({self.name})"


class QElt:
    __slots__ = ("field", "a", "b")

    def __init__(self, field: QuadField, a, b):
        self.field = field
        self.a = a
        self.b = b

    # arithmetic ---------------------------------------------------------
    def _c(self, other) -> "QElt":
        return self.field.coerce(other)

    def _pair(self, o):
        """Bring (self, o) into a common field of the (linear) tower."""
        if isinstance(o, QElt) and o.field is not self.field and o.field.depth > self.field.depth:
            return o.field.coerce(self), o
        return self, self.field.coerce(o)

    def __add__(self, o):
        x, y = self._pair(o)
        return QElt(x.field, x.a + y.a, x.b + y.b)

    __radd__ = __add__

    def __neg__(self):
        return QElt(self.field, -self.a, -self.b)

    def __sub__(self, o):
        x, y = self._pair(o)
        return QElt(x.field, x.a - y.a, x.b - y.b)

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        x, y = self._pair(o)
        r = x.field.r
        return QElt(x.field, x.a * y.a + x.b * y.b * r, x.a * y.b + x.b * y.a)

    __rmul__ = __mul__

    def conj(self) -> "QElt":
        """Galois conjugate a - b*sqrt(r) over the base field."""
        return QElt(self.field, self.a, -self.b)

    def norm_to_base(self):
        return self.a * self.a - self.b * self.b * self.field.r

    def inverse(self) -> "QElt":
        n = self.norm_to_base()
        if self.field.base.sign(n) == 0:
            raise ZeroDivisionError("inverse of zero")
        return QElt(self.field, self.a / n, -self.b / n)

    def __truediv__(self, o):
        x, y = self._pair(o)
        return x * y.inverse()

    def __rtruediv__(self, o):
        return self.inverse() * o

    def __pow__(self, n: int):
        if n < 0:
            return self.inverse() ** (-n)
        result, base = self.field.one(), self
        while n:
            if n & 1:
                result = result * base
            base = base * base
            n >>= 1
        return result

    # order / equality ---------------------------------------------------
    def sign(self) -> int:
        bs = self.field.base.sign
        sa, sb = bs(self.a), bs(self.b)
        if sb == 0:
            return sa
        if sa == 0 or sa == sb:
            return sb if sa == 0 else sa
        # opposite signs: compare a^2 with b^2 r (never equal: r non-square)
        d = self.a * self.a - self.b * self.b * self.field.r
        return sa if bs(d) > 0 else sb

    def is_zero(self) -> bool:
        return self.sign() == 0

    def __eq__(self, o):
        try:
            return (self - o).is_zero()
        except TypeError:
            return NotImplemented

    def __hash__(self):
        d = descend(self)
        return hash(d) if not isinstance(d, QElt) else hash((d.field.name, d.a, d.b))

    def __lt__(self, o):
        return (self - o).sign() < 0

    def __le__(self, o):
        return (self - o).sign() <= 0

    def __gt__(self, o):
        return (self - o).sign() > 0

    def __ge__(self, o):
        return (self - o).sign() >= 0

    # inspection ---------------------------------------------------------
    def in_base(self) -> bool:
        return self.field.base.sign(self.b) == 0

    def approx(self) -> float:
        ap = self.field.base.approx
        return ap(self.a) + ap(self.b) * sqrt(ap(self.field.r))

    def to_json(self):
        tj = self.field.base.to_json
        return {"field": self.field.name, "a": tj(self.a), "b": tj(self.b)}

    def __repr__(self):
        return f"({self.a!r} + {self.b!r}*sqrt[{self.field.name}])"


def descend(x):
    """Rewrite a tower element into the smallest field of the tower holding it."""
    while isinstance(x, QElt) and x.in_base():
        x = x.a
    return x


def canonical_q_sqrt(x, d: int) -> dict:
    """Canonical invariant form p + q*sqrt(d) (p, q rational) for an element of a
    tower whose level-1 field is Q(sqrt(d)).  Shared serialization boundary
    between the primary kernel and independent witnesses."""
    x = descend(x)
    if isinstance(x, QElt):
        if x.field.base is not QQ or x.field.r != d:
            raise ValueError("element does not lie in Q(sqrt(%d))" % d)
        p, q = x.a, x.b
    else:
        p, q = QQ.coerce(x), Fraction(0)
    return {"rational": QQ.to_json(p), f"sqrt{d}": QQ.to_json(q)}


# Standard fields --------------------------------------------------------
Q5 = QuadField(QQ, 5, "Q(sqrt5)")
Q3 = QuadField(QQ, 3, "Q(sqrt3)")
PHI = (Q5.one() + Q5.gen) / 2
