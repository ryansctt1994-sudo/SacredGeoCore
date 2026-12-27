"""Flower of Life and Metatron's Cube: which Platonic solids are really there?

    python -m research.lab.metatron_cube            # recompute and print the result
    python -m research.lab.metatron_cube --write    # rewrite the snapshot and SVGs

Exact arithmetic throughout; floats appear only in the SVG renders.

Coordinates.  A point is a pair (x, y) of rationals meaning x + y*zeta, where
zeta = exp(i pi/3).  Squared length is x^2 + x y + y^2.  Every centre in both
figures has integer coordinates.  See docs/METATRON_CUBE.md for the proofs.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from math import gcd, isqrt, sqrt
from pathlib import Path

from smc.exact import PHI, Q5
from smc.geometry.polyhedra import analyse, crs, dot, solid_vertices, sub

from research.lab import gate

RESEARCH = Path(__file__).resolve().parents[1]
RESULT = RESEARCH / "results" / "metatron_cube_v0.1.json"
RENDERS = RESEARCH / "renders"
ORIGIN = (0, 0)


# ------------------------------------------------------------ the two figures
def plus(p, q):
    return (p[0] + q[0], p[1] + q[1])


def minus(p, q):
    return (p[0] - q[0], p[1] - q[1])


def norm(p):
    return p[0] * p[0] + p[0] * p[1] + p[1] * p[1]


def square(p):
    """(x + y zeta)^2, using zeta^2 = zeta - 1."""
    return (p[0] * p[0] - p[1] * p[1], 2 * p[0] * p[1] + p[1] * p[1])


def rotate60(p):
    return (-p[1], p[0] + p[1])


def reflect(p):
    """Complex conjugation: zeta -> 1 - zeta."""
    return (p[0] + p[1], -p[1])


def symmetries():
    """The 12 symmetries of the hexagonal figures, as functions."""
    def make(turns, flip):
        def f(p):
            p = reflect(p) if flip else p
            for _ in range(turns):
                p = rotate60(p)
            return p
        return f
    return [make(k, flip) for k in range(6) for flip in (False, True)]


FLOWER = sorted((x, y) for x in range(-2, 3) for y in range(-2, 3) if abs(x + y) <= 2)
HEXAGON = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
METATRON = sorted([ORIGIN] + HEXAGON + [(2 * x, 2 * y) for x, y in HEXAGON])


def circle_meets(c1, c2):
    """Common points of two unit circles with lattice centres at distance <= 2.

    The points are m +/- h*n, with m the midpoint, n the unit normal and
    h^2 = 1 - N/4.  With i*sqrt(3) = 2 zeta - 1, the offset is
    (c2 - c1) * i*sqrt(3) * s, where 3 s^2 N = 1 - N/4.
    """
    d = minus(c2, c1)
    n = norm(d)
    s2 = Fraction(4 - n, 12 * n)
    s = Fraction(isqrt(s2.numerator), isqrt(s2.denominator))
    if s * s != s2:
        raise ValueError("intersection is not in Q(zeta)")
    turned = (-d[0] - 2 * d[1], 2 * d[0] + d[1])  # d * (2 zeta - 1)
    mid = (Fraction(c1[0] + c2[0], 2), Fraction(c1[1] + c2[1], 2))
    off = (turned[0] * s, turned[1] * s)
    return {plus(mid, off), minus(mid, off)}


def line_through(p, q):
    """Primitive integer (a, b, c) with a x + b y = c, for integer points."""
    a, b = q[1] - p[1], p[0] - q[0]
    c = a * p[0] + b * p[1]
    g = gcd(gcd(a, b), c)
    if a < 0 or (a == 0 and b < 0):
        g = -g
    return (a // g, b // g, c // g)


def flower_facts():
    meets = set()
    pairs = {1: 0, 3: 0, 4: 0}
    for p, q in combinations(FLOWER, 2):
        n = norm(minus(p, q))
        if n <= 4:
            pairs[n] += 1
            meets |= circle_meets(p, q)
    left_over = sorted(set(FLOWER) - set(METATRON))
    return {
        "circles": len(FLOWER),
        "vesica_pairs": pairs[1],
        "tangent_pairs": pairs[4],
        "intersection_points": len(meets),
        "intersections_all_on_lattice": all(v.denominator == 1 for p in meets for v in p),
        "metatron_centres_among_flower_centres": len(set(METATRON) & set(FLOWER)),
        "flower_centres_unused_by_metatron": len(left_over),
        "unused_centre_squared_distance": sorted({norm(p) for p in left_over}),
    }


def metatron_facts():
    segments = list(combinations(METATRON, 2))
    lines = sorted({line_through(p, q) for p, q in segments})
    crossings = set()
    for (a, b, c), (d, e, f) in combinations(lines, 2):
        det = a * e - b * d
        if det:
            crossings.add((Fraction(c * e - b * f, det), Fraction(a * f - c * d, det)))
    return {
        "points": len(METATRON), "segments": len(segments), "distinct_lines": len(lines),
        "line_crossing_points": len(crossings),
    }, lines


# ------------------------------------------------------------ positive half: exhaustive search
def is_orthographic(z1, z2, z3):
    """Gauss: z1, z2, z3 are the images of three equal perpendicular axes under
    an orthographic projection (up to scale) iff z1^2 + z2^2 + z3^2 = 0, not all 0."""
    total = plus(plus(square(z1), square(z2)), square(z3))
    return total == ORIGIN and any(z != ORIGIN for z in (z1, z2, z3))


def tetrahedron_views(points):
    """Vertices t+z1+z2+z3, t+z1-z2-z3, t-z1+z2-z3, t-z1-z2+z3 (scaled by 4)."""
    for a, b, c, d in combinations_with_replacement(points, 4):
        z1 = minus(plus(a, b), plus(c, d))
        z2 = minus(plus(a, c), plus(b, d))
        z3 = minus(plus(a, d), plus(b, c))
        if is_orthographic(z1, z2, z3):
            yield (a, b, c, d)


def cube_views(points):
    """One vertex and its three edge vectors determine the image."""
    allowed, seen = set(points), set()
    for a in points:
        edges = [minus(p, a) for p in points]
        for e1, e2, e3 in combinations_with_replacement(edges, 3):
            if not is_orthographic(e1, e2, e3):
                continue
            image = []
            for i, j, k in product((0, 1), repeat=3):
                image.append((a[0] + i * e1[0] + j * e2[0] + k * e3[0],
                              a[1] + i * e1[1] + j * e2[1] + k * e3[1]))
            key = tuple(sorted(image))
            if allowed.issuperset(image) and key not in seen:
                seen.add(key)
                yield key


def octahedron_views(points):
    """Three opposite-vertex pairs sharing a midpoint (scaled by 2)."""
    by_sum = {}
    for p, q in combinations_with_replacement(points, 2):
        by_sum.setdefault(plus(p, q), []).append((p, q))
    for pairs in by_sum.values():
        for trio in combinations_with_replacement(pairs, 3):
            if is_orthographic(*(minus(p, q) for p, q in trio)):
                yield tuple(sorted(v for pair in trio for v in pair))


SEARCHES = {"tetrahedron": tetrahedron_views, "cube": cube_views, "octahedron": octahedron_views}


def view_summary(name, points=METATRON):
    views = sorted({tuple(sorted(v)) for v in SEARCHES[name](points)})
    syms = symmetries()
    classes = {}
    for v in views:
        orbit = min(tuple(sorted(f(p) for p in v)) for f in syms)
        classes.setdefault(orbit, []).append(v)
    return {
        "exact_views": len(views),
        "views_up_to_symmetry": len(classes),
        "views_with_all_vertices_distinct": sum(len(set(v)) == len(v) for v in views),
        "representatives": [[list(p) for p in rep] for rep in sorted(classes)],
    }


# ------------------------------------------------------------ negative half: the golden obstruction
def pentagons(name):
    """Regular pentagons in the solid: (normal, offset, five vertices).
    Icosahedron: the neighbours of each vertex.  Dodecahedron: the faces."""
    pts = solid_vertices(name)
    a = analyse(pts)
    if name == "icosahedron":
        groups = [[w for e in a["edges"] for w in e if v in e and w != v] for v in range(len(pts))]
    else:
        groups = [sorted(f) for f in a["faces"]]
    out = []
    for g in groups:
        five = [pts[i] for i in g]
        n = crs(sub(five[1], five[0]), sub(five[2], five[0]))
        offset = dot(n, five[0])
        if len(five) != 5 or any(dot(n, p) != offset for p in five):
            raise AssertionError("not five coplanar vertices")
        out.append((n, offset, five))
    return out


def cross_ratio(n, p):
    """Cross-ratio of the rays p0->p1..p4.  Unchanged by every projective map of
    the plane, and rational whenever the five points have rational coordinates."""
    area = lambda i, j: dot(n, crs(sub(p[i], p[0]), sub(p[j], p[0])))
    return (area(1, 3) * area(2, 4)) / (area(1, 4) * area(2, 3))


def parallel(u, v):
    return all(c == 0 for c in crs(u, v))


def golden_obstruction(name):
    found = pentagons(name)
    ratios = [cross_ratio(n, five) for n, _, five in found]
    paired = all(any(parallel(n, m) and dot(n, sub(q[0], p[0])) != 0 for m, _, q in found)
                 for n, _, p in found)
    spans = any(dot(crs(u, v), w) != 0 for (u, _, _), (v, _, _), (w, _, _) in combinations(found, 3))
    return {
        "regular_pentagons": len(found),
        "every_cross_ratio_irrational": all(not r.in_base() for r in ratios),
        "every_pentagon_plane_has_a_distinct_parallel_partner": paired,
        "pentagon_normals_span_space": spans,
        "excluded_from_every_projection": all(not r.in_base() for r in ratios) and paired and spans,
    }


def threefold_radii(name):
    """Squared radii (with multiplicity) of the orthographic view down (1,1,1)."""
    axis = (Q5(1), Q5(1), Q5(1))
    counts = []
    for p in solid_vertices(name):
        r = dot(p, p) - dot(p, axis) * dot(p, axis) / 3
        for entry in counts:
            if entry[0] == r:
                entry[1] += 1
                break
        else:
            counts.append([r, 1])
    top = max((r for r, _ in counts), key=lambda r: r)
    return [(r / top, n) for r, n in sorted(counts, key=lambda e: e[0])]


def icosahedron_hexagons():
    """Down a 3-fold axis the icosahedron is two concentric hexagons.  Compare the
    axis images e_k -> w^k (w = zeta^2): vertex (0,a,b phi) -> a w + b phi w^2."""
    w, w2 = (-1, 1), (0, -1)
    img = lambda a: tuple(a * Q5(u) + PHI * v for u, v in zip(w, w2))
    inner, outer = img(1), img(-1)
    inner = tuple(PHI * c for c in inner)  # rescale inner hexagon by phi
    aligned = any(all(x == y for x, y in zip(inner, turned)) for turned in _turns(outer))
    return {"inner_times_phi_is_a_60_degree_turn_of_outer": aligned}


def _turns(p):
    for _ in range(6):
        yield p
        p = rotate60(p)


# ------------------------------------------------------------ what circles add
def squarefree(n):
    k = 2
    while k * k <= n:
        while n % (k * k) == 0:
            n //= k * k
        k += 1
    return n


def circle_line_fields(centres, radius2, lines):
    """Squarefree d such that some line meets some circle at a point needing sqrt(d)."""
    found = {}
    for a, b, c in lines:
        g = _bezout(a, b)
        base, step = (g[0] * c, g[1] * c), (-b, a)
        for centre in centres:
            q = minus(base, centre)
            qa = norm(step)
            qb = 2 * q[0] * step[0] + q[0] * step[1] + q[1] * step[0] + 2 * q[1] * step[1]
            disc = Fraction(qb * qb - 4 * qa * (norm(q) - radius2))
            if disc < 0:
                continue
            d = squarefree(disc.numerator * disc.denominator) if disc else 1
            found[d] = found.get(d, 0) + 1
    return found


def _bezout(a, b):
    """(x, y) with a x + b y = 1, for coprime a, b."""
    x0, y0, x1, y1 = 1, 0, 0, 1
    while b:
        q, (a, b) = a // b, (b, a % b)
        x0, x1, y0, y1 = x1, x0 - q * x1, y1, y0 - q * y1
    return (x0, y0) if a == 1 else (-x0, -y0)


# ------------------------------------------------------------ result
def run():
    facts, lines = metatron_facts()
    flower = flower_facts()
    views = {name: view_summary(name) for name in SEARCHES}
    golden = {name: golden_obstruction(name) for name in ("icosahedron", "dodecahedron")}
    fields = {"metatron_circles_radius_1/2": circle_line_fields(METATRON, Fraction(1, 4), lines),
              "flower_circles_radius_1": circle_line_fields(FLOWER, 1, lines)}
    hexagons = icosahedron_hexagons()
    radii = threefold_radii("icosahedron")
    checks = {
        "flower_intersections_all_on_lattice": flower["intersections_all_on_lattice"],
        "metatron_centres_are_flower_centres": flower["metatron_centres_among_flower_centres"] == 13,
        "k13_has_78_segments": facts["segments"] == 78,
        "tetrahedron_cube_octahedron_found": all(v["exact_views"] > 0 for v in views.values()),
        "icosahedron_dodecahedron_excluded": all(v["excluded_from_every_projection"] for v in golden.values()),
        "icosahedron_needs_hexagon_ratio_phi": (
            hexagons["inner_times_phi_is_a_60_degree_turn_of_outer"]
            and [n for _, n in radii] == [6, 6] and radii[0][0] * PHI * PHI == 1),
    }
    return {
        "object_id": "LAB.METATRON.PLATONIC",
        "version": "0.1",
        "standing": "RESEARCH_SNAPSHOT_NOT_A_RECEIPT",
        "claim_type": "MATH",
        "coordinates": "(x, y) means x + y*exp(i*pi/3)",
        "flower_of_life": flower,
        "metatrons_cube": facts,
        "orthographic_views_on_the_13_centres": views,
        "golden_obstruction": golden,
        "icosahedron_down_a_3_fold_axis": hexagons,
        "square_roots_from_line_circle_meetings": {
            k: sorted(v) for k, v in fields.items()},
        "checks": checks,
        "status": "PASS" if all(checks.values()) else "FAIL",
        "does_not_establish": [
            "anything about points constructed with a compass as well as a straightedge",
            "that approximate drawings of all five solids are impossible",
            "historical origin, age or intended meaning of either figure",
            "independent reproduction (R2)",
        ],
    }


def dumps(doc):
    return json.dumps(doc, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


# ------------------------------------------------------------ renders (floats from here on)
INK, GOLD, RED, PALE = "#2f4858", "#d99a2b", "#b5452c", "#c9bfa8"


def _xy(p, scale, cx, cy):
    return cx + scale * (float(p[0]) + float(p[1]) / 2), cy - scale * float(p[1]) * sqrt(3) / 2


def _seg(p, q, colour, width):
    return (f'<line x1="{p[0]:.2f}" y1="{p[1]:.2f}" x2="{q[0]:.2f}" y2="{q[1]:.2f}" '
            f'stroke="{colour}" stroke-width="{width}" stroke-linecap="round"/>')


def _circle(p, r, colour, width=1.0, fill="none"):
    return (f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{r:.2f}" fill="{fill}" '
            f'stroke="{colour}" stroke-width="{width}"/>')


def _text(x, y, s, size=14, colour=INK):
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" fill="{colour}">{s}</text>'


def _page(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'font-family="Georgia, serif">\n<title>{title}</title>\n'
            f'<rect width="100%" height="100%" fill="#fbf8f1"/>\n' + "\n".join(body) + "\n</svg>\n")


def flower_svg():
    s, cx, cy = 62, 240, 235
    body = [_circle(_xy(p, s, cx, cy), s, INK, 1.3) for p in FLOWER]
    body += [_circle(_xy(p, s, cx, cy), 5, RED, 1, RED if p in METATRON else "#fbf8f1") for p in FLOWER]
    body += [_text(cx, 26, "Flower of Life: 19 unit circles", 16),
             _text(cx, 455, "Filled: the 13 centres Metatron’s Cube uses.  Open: the 6 it skips.", 13),
             _text(cx, 474, "Float view of an exact construction. Not evidence.", 11, "#8a8172")]
    return _page(480, 485, "Flower of Life", body)


def _edges(name):
    return analyse(solid_vertices(name))["edges"]


def _threefold(name, scale):
    """Float view down (1,1,1), scaled so the outermost vertex has length `scale`."""
    pts = [tuple(c.approx() for c in p) for p in solid_vertices(name)]
    flat = [((x - y) / sqrt(2), (x + y - 2 * z) / sqrt(6)) for x, y, z in pts]
    ref = max(flat, key=lambda p: p[0] ** 2 + p[1] ** 2)
    big = ref[0] ** 2 + ref[1] ** 2
    k = scale / big  # turn `ref` onto the positive horizontal axis
    return [((x * ref[0] + y * ref[1]) * k, (y * ref[0] - x * ref[1]) * k) for x, y in flat]


def metatron_svg():
    w, h, s = 1000, 760, 72
    body = [_text(w / 2, 30, "Which Platonic solids are exactly in Metatron’s Cube?", 20)]
    panels = [("tetrahedron", 170, 205, True), ("cube", 500, 205, True), ("octahedron", 830, 205, True),
              ("icosahedron", 330, 555, False), ("dodecahedron", 670, 555, False)]
    for name, cx, cy, fits in panels:
        pts = [_xy(p, s, cx, cy) for p in METATRON]
        body += [_seg(p, q, "#e4dcc8", 0.6) for p, q in combinations(pts, 2)]
        view = [(cx + x, cy - y) for x, y in _threefold(name, 2 * s)]
        body += [_seg(view[i], view[j], INK if fits else RED, 2.2) for i, j in _edges(name)]
        body += [_circle(p, 4.5, PALE, 1, PALE) for p in pts]
        for v in view:
            hit = any((v[0] - p[0]) ** 2 + (v[1] - p[1]) ** 2 < 1e-6 for p in pts)
            body.append(_circle(v, 4.5, INK if hit else RED, 1.4, GOLD if hit else "#fbf8f1"))
        body.append(_text(cx, cy + 165, f"{name}: " + ("exact" if fits else "does not fit"), 15,
                          INK if fits else RED))
    body += [_text(w / 2, 738, "Views down a 3-fold axis, outermost vertices on the outer hexagon. "
                   "Gold = on one of the 13 centres; open red = misses.  Float view, not evidence.", 12, "#8a8172")]
    return _page(w, h, "Metatron's Cube and the Platonic solids", body)


SVGS = {"flower_of_life.svg": flower_svg, "metatron_platonic.svg": metatron_svg}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--write"]):
        print(__doc__)
        return 2
    doc = run()

    def save():
        RESULT.parent.mkdir(exist_ok=True)
        RENDERS.mkdir(exist_ok=True)
        RESULT.write_text(dumps(doc), encoding="utf-8")
        for name, render in SVGS.items():
            (RENDERS / name).write_text(render(), encoding="utf-8")
    return gate.finish(dumps(doc), gate.not_pass(doc), save if argv else None)


if __name__ == "__main__":
    raise SystemExit(main())
