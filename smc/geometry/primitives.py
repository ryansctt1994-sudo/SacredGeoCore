"""L1 - Geometric primitives over an exact ordered field."""
from __future__ import annotations


class Pt:
    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x, self.y = x, y

    def __sub__(self, o):
        return Pt(self.x - o.x, self.y - o.y)

    def __add__(self, o):
        return Pt(self.x + o.x, self.y + o.y)

    def scale(self, t):
        return Pt(self.x * t, self.y * t)

    def __eq__(self, o):
        return self.x == o.x and self.y == o.y

    def approx(self):
        f = lambda v: v.approx() if hasattr(v, "approx") else float(v)
        return (f(self.x), f(self.y))


def dot(u: Pt, v: Pt):
    return u.x * v.x + u.y * v.y


def cross(u: Pt, v: Pt):
    return u.x * v.y - u.y * v.x


def dist2(p: Pt, q: Pt):
    d = p - q
    return dot(d, d)


def line_intersection(p1: Pt, p2: Pt, q1: Pt, q2: Pt) -> tuple[Pt, object]:
    """Intersection of lines p1p2 and q1q2.  Returns (point, t) with
    point = p1 + t (p2 - p1).  Raises if parallel."""
    r, s = p2 - p1, q2 - q1
    den = cross(r, s)
    if den == 0:
        raise ValueError("parallel lines")
    t = cross(q1 - p1, s) / den
    return p1 + r.scale(t), t
