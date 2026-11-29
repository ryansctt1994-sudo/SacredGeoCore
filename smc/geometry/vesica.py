"""SGC.VESICA - exact Vesica Piscis.

Two unit circles with centres C1 = (0,0), C2 = (1,0); each centre lies on the
other circle.  Field: Q(sqrt3).
"""
from __future__ import annotations

from ..exact import Q3, canonical_q_sqrt
from ..receipts import check
from .primitives import Pt, dist2

SQRT3 = Q3.gen


def build():
    z, one, half = Q3(0), Q3(1), Q3(1) / 2
    C1, C2 = Pt(z, z), Pt(one, z)
    I1, I2 = Pt(half, SQRT3 / 2), Pt(half, -SQRT3 / 2)
    return {"C1": C1, "C2": C2, "I1": I1, "I2": I2, "r2": one}


def verify():
    g = build()
    C1, C2, I1, I2, r2 = g["C1"], g["C2"], g["I1"], g["I2"], g["r2"]
    checks = [
        check("centres_on_each_other", dist2(C1, C2) == r2),
        check("intersections_on_both_circles",
              all(dist2(I, C) == r2 for I in (I1, I2) for C in (C1, C2))),
        # Subtracting the circle equations gives the radical line x = 1/2;
        # substituting yields y^2 = 3/4, which has exactly two roots.
        check("intersections_complete", I1.x == Q3(1) / 2 and I1.y * I1.y == Q3(3) / 4 and I1.y.sign() > 0 and I2.y == -I1.y,
              "radical axis x=1/2, y^2=3/4: exactly two intersection points"),
        check("equilateral_triangles",
              all(dist2(C1, C2) == dist2(C1, I) == dist2(C2, I) for I in (I1, I2))),
    ]
    height2 = dist2(I1, I2)
    width2 = dist2(C1, C2)  # lens spans x in [0, 1]: from C1 (on circle 2) to C2 (on circle 1)
    checks.append(check("lens.height_over_width_is_sqrt3", height2 / width2 == 3,
                        "(h/w)^2 = 3, both positive  =>  h/w = sqrt3"))
    rhombus_area = (C2.x - C1.x) * (I1.y - I2.y) / 2
    checks.append(check("rhombus.area", rhombus_area == SQRT3 / 2))
    invariants = {
        "height_over_width_squared": canonical_q_sqrt(height2 / width2, 3),
        "height_squared_unit_radius": canonical_q_sqrt(height2, 3),
        "rhombus_area_unit_radius": canonical_q_sqrt(rhombus_area, 3),
    }
    g["notes"] = ["lens area (unit radius) = 2*pi/3 - sqrt3/2: transcendental, recorded as a formula only, "
                  "NOT certified by this kernel and excluded from invariants"]
    return checks, invariants, g
