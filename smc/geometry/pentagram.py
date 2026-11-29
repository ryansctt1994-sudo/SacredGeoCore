"""SGC.PENTAGRAM - exact regular pentagon / pentagram and the golden ratio.

Field: K = Q(sqrt5)(s),  s = sqrt(10 + 2 sqrt5).
Vertices P_k = (cos 72k deg, sin 72k deg), with
    cos72 = (sqrt5 - 1)/4,   sin72 = s/4,
    cos144 = -(sqrt5 + 1)/4, sin144 = sqrt(10 - 2 sqrt5)/4 = sqrt5/s.
Nothing is assumed about these values: the construction is *verified* to be a
regular pentagon (unit circle, exact 72-degree rotation symmetry, convexity).
"""
from __future__ import annotations

from ..exact import PHI, Q5, QuadField, canonical_q_sqrt
from ..receipts import check
from .primitives import Pt, cross, dist2, line_intersection

K = QuadField(Q5, Q5(10, 2), "Q(sqrt5)(sqrt(10+2sqrt5))")
S = K.gen
SQRT5 = Q5.gen

COS72 = (SQRT5 - 1) / 4
SIN72 = K.coerce(S) / 4
COS144 = -(SQRT5 + 1) / 4
SIN144 = K.coerce(SQRT5) / S


def vertices() -> list[Pt]:
    c = [K.coerce(1), K.coerce(COS72), K.coerce(COS144), K.coerce(COS144), K.coerce(COS72)]
    s = [K.coerce(0), SIN72, SIN144, -SIN144, -SIN72]
    return [Pt(c[k], s[k]) for k in range(5)]


def rotate72(p: Pt) -> Pt:
    c, s = K.coerce(COS72), SIN72
    return Pt(p.x * c - p.y * s, p.x * s + p.y * c)


def build():
    P = vertices()
    # diagonal P0P2 is crossed by diagonals P1P4 (nearer P0) and P1P3 (nearer P2)
    X, tX = line_intersection(P[0], P[2], P[1], P[4])
    Y, tY = line_intersection(P[0], P[2], P[1], P[3])
    inner = [line_intersection(P[k], P[(k + 2) % 5], P[(k + 1) % 5], P[(k + 4) % 5])[0] for k in range(5)]
    return {"P": P, "X": X, "Y": Y, "tX": tX, "tY": tY, "inner": inner}


def verify():
    g = build()
    P, X, Y, inner = g["P"], g["X"], g["Y"], g["inner"]
    phi = K.coerce(PHI)
    phi2 = phi * phi
    side2 = dist2(P[0], P[1])
    diag2 = dist2(P[0], P[2])
    checks = []
    checks.append(check("phi.minimal_polynomial", PHI * PHI - PHI - 1 == 0, "phi^2 - phi - 1 = 0"))
    checks.append(check("phi.positive", PHI.sign() > 0))
    checks.append(check("pentagon.on_unit_circle", all(dist2(p, Pt(K.zero(), K.zero())) == 1 for p in P)))
    checks.append(check("pentagon.rotation_symmetry_72deg",
                        all(rotate72(P[k]) == P[(k + 1) % 5] for k in range(5)),
                        "R_72(P_k) = P_{k+1} exactly"))
    checks.append(check("pentagon.convex_ccw",
                        all(cross(P[(k + 1) % 5] - P[k], P[(k + 2) % 5] - P[(k + 1) % 5]).sign() > 0 for k in range(5))))
    checks.append(check("pentagon.equal_sides", all(dist2(P[k], P[(k + 1) % 5]) == side2 for k in range(5))))
    checks.append(check("pentagon.equal_diagonals", all(dist2(P[k], P[(k + 2) % 5]) == diag2 for k in range(5))))
    ratio2 = diag2 / side2
    checks.append(check("golden.diagonal_over_side", ratio2 == phi2,
                        "(d/s)^2 = phi^2 and d/s > 0, phi > 0  =>  d/s = phi"))
    # golden cuts along a single diagonal P0 -- X -- Y -- P2
    a2, b2 = dist2(P[0], X), dist2(X, Y)
    checks.append(check("golden.order_on_diagonal", 0 < g["tX"] < g["tY"] < 1))
    checks.append(check("golden.P0Y_over_P0X", dist2(P[0], Y) / a2 == phi2))
    checks.append(check("golden.P0X_over_XY", a2 / b2 == phi2))
    checks.append(check("golden.P0P2_over_P0Y", diag2 / dist2(P[0], Y) == phi2))
    checks.append(check("golden.chord_equals_side", dist2(P[0], Y) == side2,
                        "|P0Y| = |P0P1|: the long golden segment equals the pentagon side"))
    inner_side2 = dist2(inner[0], inner[1])
    checks.append(check("inner.regular", all(dist2(inner[k], inner[(k + 1) % 5]) == inner_side2 for k in range(5))))
    checks.append(check("inner.scale_phi_minus2", side2 / inner_side2 == phi2 * phi2,
                        "outer/inner side = phi^2 (squared: phi^4)"))
    invariants = {
        "diagonal_over_side_squared": canonical_q_sqrt(ratio2, 5),
        "segment_ratio_squared": canonical_q_sqrt(a2 / b2, 5),
        "outer_over_inner_side_squared": canonical_q_sqrt(side2 / inner_side2, 5),
        "side_squared_unit_circumradius": canonical_q_sqrt(side2, 5),
        "diagonal_squared_unit_circumradius": canonical_q_sqrt(diag2, 5),
    }
    return checks, invariants, g
