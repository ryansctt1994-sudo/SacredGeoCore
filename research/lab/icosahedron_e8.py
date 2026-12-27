"""From the icosahedron to E8, exactly.

    python -m research.lab.icosahedron_e8            # recompute and print the result
    python -m research.lab.icosahedron_e8 --write    # rewrite the snapshot and SVG

All arithmetic is on integers; floats appear only in the SVG render.

Numbers.  (u, v) means u + v*phi, with phi^2 = phi + 1.
Quaternions.  Four such numbers, storing TWICE the quaternion, so every
symmetry of the icosahedron has integer entries.
This is known mathematics, recomputed.  See docs/ICOSAHEDRON_TO_E8.md.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import combinations, product
from math import cos, isqrt, pi, sqrt
from pathlib import Path

from research.lab import gate
from smc.exceptional.cayley_dickson import fano_lines, table
from smc.geometry.polyhedra import solid_vertices

RESEARCH = Path(__file__).resolve().parents[1]
RESULT = RESEARCH / "results" / "icosahedron_e8_v0.1.json"
RENDER = RESEARCH / "renders" / "icosahedron_e8.svg"


# ------------------------------------------------------------ Z[phi] and quaternions
def zmul(a, b):
    return (a[0] * b[0] + a[1] * b[1], a[0] * b[1] + a[1] * b[0] + a[1] * b[1])


def zsum(terms):
    terms = list(terms)
    return (sum(t[0] for t in terms), sum(t[1] for t in terms))


def zneg(a):
    return (-a[0], -a[1])


def halve(q):
    if any(c % 2 for z in q for c in z):
        raise ValueError("not divisible by 2")
    return tuple((z[0] // 2, z[1] // 2) for z in q)


def _raw(p, q):
    a, b, c, d = p
    e, f, g, h = q
    n = zneg
    return (zsum((zmul(a, e), n(zmul(b, f)), n(zmul(c, g)), n(zmul(d, h)))),
            zsum((zmul(a, f), zmul(b, e), zmul(c, h), n(zmul(d, g)))),
            zsum((zmul(a, g), n(zmul(b, h)), zmul(c, e), zmul(d, f))),
            zsum((zmul(a, h), zmul(b, g), n(zmul(c, f)), zmul(d, e))))


def qmul(p, q):
    """Product of quaternions stored doubled."""
    return halve(_raw(p, q))


def conj(q):
    return (q[0], zneg(q[1]), zneg(q[2]), zneg(q[3]))


def qneg(q):
    return tuple(zneg(z) for z in q)


def over_phi(q):
    """q / phi = q * (phi - 1)."""
    return tuple(zmul(z, (-1, 1)) for z in q)


def hdot(p, q):
    """Ordinary inner product of the doubled quaternions, in Z[phi] (4 for a unit with itself)."""
    return zsum(zmul(a, b) for a, b in zip(p, q))


def form(p, q):
    """The rational inner product: 2(u + v) where u + v*phi is the ordinary one.
    It is positive definite: u + v = Tr(l*z) with l = phi/sqrt5, positive in both embeddings."""
    u, v = hdot(p, q)
    if (u + v) % 2:
        raise ValueError("non-integral inner product")
    return (u + v) // 2


ONE = ((2, 0), (0, 0), (0, 0), (0, 0))


# ------------------------------------------------------------ step 1: symmetries of the icosahedron
def icosahedron():
    """The kernel's own vertex set, rewritten from Q(sqrt5) to Z[phi]."""
    out = []
    for p in solid_vertices("icosahedron"):
        coords = []
        for c in p:
            v, u = 2 * c.b, c.a - c.b
            if v.denominator != 1 or u.denominator != 1:
                raise ValueError("vertex not in Z[phi]")
            coords.append((int(u), int(v)))
        out.append(tuple(coords))
    return out


def fifth_turn(vertex):
    """Rotation by 72 degrees about a vertex: (phi + vertex/phi)/2, stored doubled."""
    return ((0, 1),) + tuple(zmul(c, (-1, 1)) for c in vertex)


def generate(generators):
    found, frontier = {ONE}, [ONE]
    while frontier:
        fresh = {qmul(a, g) for a in frontier for g in generators} - found
        found |= fresh
        frontier = list(fresh)
        if len(found) > 1000:
            raise ValueError("group is larger than expected")
    return sorted(found)


def rotate(q, vertex):
    """q v q^-1 for a unit q stored doubled."""
    w = _raw(_raw(q, ((0, 0),) + vertex), conj(q))
    image = halve(halve(w))
    if image[0] != (0, 0):
        raise AssertionError("rotation left the 3-space")
    return image[1:]


# ------------------------------------------------------------ root systems
def is_root_system(roots):
    """Closed under its own reflections, with integral inner products and norm 2."""
    members = set(roots)
    for r in roots:
        if form(r, r) != 2:
            return False
        for s in roots:
            k = form(r, s)
            if tuple((a[0] - k * b[0], a[1] - k * b[1]) for a, b in zip(s, r)) not in members:
                return False
    return True


def simple_roots(roots, flat, inner):
    """Positive roots (for a generic direction) that are not a sum of two positive roots."""
    rows = {r: flat(r) for r in roots}
    base = 1009
    height = {r: sum(c * base ** i for i, c in enumerate(v)) for r, v in rows.items()}
    if any(h == 0 for h in height.values()):
        raise ValueError("direction is not generic")
    positive = [r for r in roots if height[r] > 0]
    vectors = {rows[r] for r in positive}
    simple = [r for r in positive if not any(
        tuple(a - b for a, b in zip(rows[r], v)) in vectors for v in vectors)]
    simple.sort(key=lambda r: height[r])
    return simple, [[inner(a, b) for b in simple] for a in simple]


def flat_quaternion(q):
    return tuple(c for z in q for c in z)


def dynkin_type(cartan):
    """Name a connected simply-laced finite Dynkin diagram, else raise."""
    n = len(cartan)
    if any(cartan[i][i] != 2 for i in range(n)) or any(
            cartan[i][j] not in (0, -1) for i in range(n) for j in range(n) if i != j):
        raise ValueError("not a simply-laced Cartan matrix")
    adj = {i: [j for j in range(n) if j != i and cartan[i][j]] for i in range(n)}
    seen, stack = {0}, [0]
    while stack:
        for j in adj[stack.pop()]:
            if j not in seen:
                seen.add(j)
                stack.append(j)
    if len(seen) != n or sum(map(len, adj.values())) != 2 * (n - 1):
        raise ValueError("diagram is not a tree")
    hubs = [i for i in adj if len(adj[i]) > 2]
    if not hubs:
        return f"A{n}"
    if len(hubs) > 1 or len(adj[hubs[0]]) != 3:
        raise ValueError("not of finite type")
    arms = []
    for j in adj[hubs[0]]:
        length, prev, here = 1, hubs[0], j
        while len(adj[here]) == 2:
            prev, here = here, next(k for k in adj[here] if k != prev)
            length += 1
        arms.append(length)
    arms.sort()
    if arms[:2] == [1, 1]:
        return f"D{n}"
    if arms[:2] == [1, 2] and arms[2] in (2, 3, 4):
        return f"E{n}"
    raise ValueError("not of finite type")


def determinant(matrix):
    m = [[Fraction(x) for x in row] for row in matrix]
    det = Fraction(1)
    for c in range(len(m)):
        pivot = next((r for r in range(c, len(m)) if m[r][c]), None)
        if pivot is None:
            return Fraction(0)
        if pivot != c:
            m[c], m[pivot], det = m[pivot], m[c], -det
        det *= m[c][c]
        for r in range(c + 1, len(m)):
            f = m[r][c] / m[c][c]
            m[r] = [a - f * b for a, b in zip(m[r], m[c])]
    return det


def count_by_norm(gram, bound):
    """Number of integer vectors x with x.G.x = k, for every 0 < k <= bound (exhaustive).
    Completes squares: Q = sum d_i (x_i + sum_{j>i} u_ij x_j)^2."""
    n = len(gram)
    g = [[Fraction(x) for x in row] for row in gram]
    d, u = [], [[Fraction(0)] * n for _ in range(n)]
    for i in range(n):
        d.append(g[i][i])
        if g[i][i] <= 0:
            raise ValueError("form is not positive definite")
        for j in range(i + 1, n):
            u[i][j] = g[i][j] / g[i][i]
        for r in range(i + 1, n):
            for c in range(i + 1, n):
                g[r][c] -= g[i][r] * g[i][c] / g[i][i]
    counts = {}
    x = [0] * n

    def search(i, left):
        if i < 0:
            counts[bound - left] = counts.get(bound - left, 0) + 1
            return
        centre = -sum(u[i][j] * x[j] for j in range(i + 1, n) if x[j])
        room = left / d[i]
        reach = isqrt(room.numerator // room.denominator) + 1
        mid = round(centre)
        for v in range(mid - reach - 1, mid + reach + 2):
            cost = d[i] * (v - centre) ** 2
            if cost <= left:
                x[i] = v
                search(i - 1, left - cost)
        x[i] = 0

    search(n - 1, Fraction(bound))
    counts.pop(Fraction(0))
    return {str(k): v for k, v in sorted(counts.items())}


def describe(elements):
    """The root system {q} u {q/phi} built on a set of unit icosians."""
    roots = sorted(set(elements) | {over_phi(q) for q in elements})
    simple, cartan = simple_roots(roots, flat_quaternion, form)
    return roots, simple, cartan, {
        "golden_elements": len(elements), "roots": len(roots), "rank": len(simple),
        "is_root_system": is_root_system(roots), "type": dynkin_type(cartan),
        "cartan_determinant": int(determinant(cartan)),
    }


# ------------------------------------------------------------ the Coxeter element
def h4_simple(units):
    """Four unit icosians with the H4 diagram 5-3-3 (angles 144, 120, 120 degrees)."""
    five, three, none = (0, -2), (-2, 0), (0, 0)
    a = ONE
    for b in units:
        if hdot(a, b) != five:
            continue
        for c in units:
            if hdot(b, c) != three or hdot(a, c) != none:
                continue
            for d in units:
                if hdot(c, d) == three and hdot(a, d) == none and hdot(b, d) == none:
                    return a, b, c, d
    raise AssertionError("no H4 simple system")


def h4_reflect(r, v):
    """Reflection of v in the unit icosian r: v -> -r conj(v) r."""
    return qneg(qmul(qmul(r, conj(v)), r))


def coxeter(simple, v):
    for r in simple:
        v = h4_reflect(r, v)
    return v


def solve_in_basis(basis_rows, target):
    n = len(basis_rows)
    m = [[Fraction(basis_rows[j][i]) for j in range(n)] + [Fraction(target[i])] for i in range(n)]
    for c in range(n):
        p = next(r for r in range(c, n) if m[r][c])
        m[c], m[p] = m[p], m[c]
        m[c] = [v / m[c][c] for v in m[c]]
        for r in range(n):
            if r != c and m[r][c]:
                m[r] = [a - m[r][c] * b for a, b in zip(m[r], m[c])]
    return [row[n] for row in m]


def characteristic_polynomial(a):
    """Faddeev-LeVerrier; coefficients from the leading one down."""
    n = len(a)
    coeffs, m = [Fraction(1)], [[Fraction(int(i == j)) for j in range(n)] for i in range(n)]
    for k in range(1, n + 1):
        am = [[sum(a[i][t] * m[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
        c = -sum(am[i][i] for i in range(n)) / k
        coeffs.append(c)
        m = [[am[i][j] + (c if i == j else 0) for j in range(n)] for i in range(n)]
    return [int(c) if c.denominator == 1 else str(c) for c in coeffs]


# ------------------------------------------------------------ the same E8 inside the octonions
def octonion_units(swap):
    """240 candidates, stored doubled: +-2e_i, and (+-1,+-1,+-1,+-1) on 14 index sets.
    The sets are {0}+line and complements of the Fano lines, then 0 <-> swap."""
    turn = {0: swap, swap: 0}
    quads = []
    for line in fano_lines():
        quads += [(0,) + line, tuple(i for i in range(1, 8) if i not in line)]
    out = set()
    for i in range(8):
        for s in (2, -2):
            out.add(tuple(s if j == i else 0 for j in range(8)))
    for quad in quads:
        places = [turn.get(i, i) for i in quad]
        for signs in product((1, -1), repeat=4):
            v = [0] * 8
            for i, s in zip(places, signs):
                v[i] = s
            out.add(tuple(v))
    return sorted(out)


def octonion_product(x, y, structure):
    """Product of doubled octonions, still doubled; None if not half-integral."""
    v = [0] * 8
    for i, a in enumerate(x):
        if a:
            for j, b in enumerate(y):
                if b:
                    s, k = structure[i][j]
                    v[k] += s * a * b
    return None if any(c % 2 for c in v) else tuple(c // 2 for c in v)


def closed_under_product(units):
    members, structure = set(units), table(3)
    return all(octonion_product(x, y, structure) in members for x in units for y in units)


def octonion_form(x, y):
    """Twice the ordinary inner product, so units have norm 2."""
    total = sum(a * b for a, b in zip(x, y))
    if total % 2:
        raise ValueError("non-integral inner product")
    return total // 2


def match_diagrams(cartan_a, cartan_b):
    """A permutation p with cartan_b[p[i]][p[j]] = cartan_a[i][j], or None."""
    n = len(cartan_a)

    def extend(p):
        i = len(p)
        if i == n:
            return p
        for c in range(n):
            if c not in p and all(cartan_b[c][p[j]] == cartan_a[i][j] for j in range(i)):
                done = extend(p + [c])
                if done:
                    return done
        return None
    return extend([])


def isometry_is_bijective(roots, simple, cartan, others, other_simple, other_cartan):
    """Send simple roots to simple roots; check the 240 land on the 240."""
    p = match_diagrams(cartan, other_cartan)
    if p is None:
        return False
    rows = [flat_quaternion(r) for r in simple]
    images = set()
    for r in roots:
        c = solve_in_basis(rows, flat_quaternion(r))
        images.add(tuple(sum(c[i] * other_simple[p[i]][k] for i in range(8)) for k in range(8)))
    return images == set(others)


# ------------------------------------------------------------ result
def run():
    vertices = icosahedron()
    units = generate([fifth_turn(v) for v in vertices[:3]])
    members = set(units)
    index = {v: i for i, v in enumerate(vertices)}
    actions = {}
    for q in units:
        actions.setdefault(tuple(index[rotate(q, v)] for v in vertices), []).append(q)

    # the 12 nearest neighbours of 1 among the 120
    near = [q for q in units if hdot(q, ONE) == (0, 2)]
    neighbours = sorted(tuple(zmul(c, (0, 1)) for c in q[1:]) for q in near)
    edges = sum(hdot(p, q) == (0, 2) for p, q in combinations(units, 2))

    five = [ONE]
    while len(five) == 1 or five[-1] != ONE:
        five.append(qmul(five[-1], fifth_turn(vertices[0])))
    pure = [q for q in units if q[0] == (0, 0)]
    _, _, _, pentagon = describe(five[1:])
    _, _, _, icosa = describe(pure)
    roots, simple, cartan, cell = describe(units)

    h4 = h4_simple(units)
    rows = [flat_quaternion(r) for r in simple]
    columns = [solve_in_basis(rows, flat_quaternion(coxeter(h4, r))) for r in simple]
    matrix = [[columns[j][i] for j in range(8)] for i in range(8)]
    order, moved = 1, [coxeter(h4, r) for r in simple]
    while moved != simple:
        moved, order = [coxeter(h4, r) for r in moved], order + 1

    closed = {s: closed_under_product(octonion_units(s)) for s in range(8)}
    octo = octonion_units(1)
    o_simple, o_cartan = simple_roots(octo, lambda v: v, octonion_form)
    shells = count_by_norm(cartan, 4)

    checks = {
        "120_quaternions_give_the_60_rotations_twice": (
            len(units) == 120 and len(actions) == 60
            and all(len(v) == 2 and v[0] == qneg(v[1]) for v in actions.values())),
        "neighbours_of_1_are_the_original_icosahedron": neighbours == sorted(vertices),
        "600_cell_has_720_edges": edges == 720,
        "h4_reflections_preserve_the_120": all(h4_reflect(r, q) in members for r in units for q in units),
        "chain_is_A4_D6_E8": [d["type"] for d in (pentagon, icosa, cell)] == ["A4", "D6", "E8"],
        "all_three_are_root_systems": all(d["is_root_system"] for d in (pentagon, icosa, cell)),
        "lattice_is_even_unimodular": cell["cartan_determinant"] == 1 and all(
            cartan[i][i] % 2 == 0 for i in range(8)),
        "no_other_shortest_vectors": shells == {"2": 240, "4": 2160},
        "h4_coxeter_element_is_an_e8_coxeter_element": (
            order == 30 and characteristic_polynomial(matrix) == [1, 1, 0, -1, -1, -1, 0, 1, 1]),
        "octonion_units_closed_only_after_a_swap": [closed[s] for s in range(8)] == [False] + [True] * 7,
        "octonion_units_are_the_same_e8": dynkin_type(o_cartan) == "E8" and isometry_is_bijective(
            roots, simple, cartan, octo, o_simple, o_cartan),
    }
    return {
        "object_id": "LAB.ICOSAHEDRON.E8",
        "version": "0.1",
        "standing": "RESEARCH_SNAPSHOT_NOT_A_RECEIPT",
        "claim_type": "MATH",
        "novelty": "none claimed; recomputation of known results",
        "symmetry_quaternions": len(units),
        "rotations": len(actions),
        "six_hundred_cell": {"vertices": len(units), "edges": edges, "neighbours_of_each": len(near)},
        "golden_doubling": {"pentagon": pentagon, "icosahedron": icosa, "600_cell": cell},
        "e8_cartan_matrix": cartan,
        "e8_lattice_vectors_by_norm": shells,
        "coxeter_element": {"order": order, "characteristic_polynomial": characteristic_polynomial(matrix)},
        "octonion_candidates_closed_under_product_by_swap": {str(k): v for k, v in closed.items()},
        "checks": checks,
        "status": "PASS" if all(checks.values()) else "FAIL",
        "does_not_establish": [
            "any new theorem",
            "an algebra isomorphism between icosians and octonions (the match is of lengths and angles only)",
            "the Lie group or Lie algebra E8, only its root system and lattice",
            "any physical, historical or theological claim",
            "independent reproduction (R2)",
        ],
    }


def dumps(doc):
    return json.dumps(doc, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


# ------------------------------------------------------------ render (floats from here on)
def coxeter_plane(units):
    """Points of the 120 in the plane the Coxeter element turns by 12 degrees."""
    phi = (1 + sqrt(5)) / 2
    real = lambda q: [(u + v * phi) / 2 for u, v in q]
    h4 = h4_simple(units)

    def project(q):
        total, moved = [0.0] * 4, q
        for k in range(30):
            c = cos(2 * pi * k / 30) / 15
            total = [t + c * x for t, x in zip(total, real(moved))]
            moved = coxeter(h4, moved)
        return total

    images = {q: project(q) for q in units}
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    outer = max(units, key=lambda q: (round(dot(images[q], images[q]), 9), q))
    e1 = images[outer]
    size = sqrt(dot(e1, e1))
    e1 = [x / size for x in e1]
    e2 = next(w for q in units for w in [[a - dot(images[q], e1) * b for a, b in zip(images[q], e1)]]
              if dot(w, w) > 1e-3)
    size = sqrt(dot(e2, e2))
    e2 = [x / size for x in e2]
    return {q: (dot(p, e1), dot(p, e2)) for q, p in images.items()}


def svg():
    units = generate([fifth_turn(v) for v in icosahedron()[:3]])
    flat = coxeter_plane(units)
    phi = (1 + sqrt(5)) / 2
    top = max(sqrt(x * x + y * y) for x, y in flat.values())
    pairs = [(p, q) for p, q in combinations(units, 2) if hdot(p, q) == (0, 2)]
    w, cx, cy, radius = 760, 380, 400, 330
    body = []
    for shrink, line, dot_colour, size in ((1, "#2f4858", "#2f4858", 3.4), (1 / phi, "#d99a2b", "#b5452c", 2.6)):
        k = radius / top * shrink
        at = {q: (cx + k * x, cy - k * y) for q, (x, y) in flat.items()}
        path = "".join(f"M{at[p][0]:.1f} {at[p][1]:.1f}L{at[q][0]:.1f} {at[q][1]:.1f}" for p, q in pairs)
        body.append(f'<path d="{path}" stroke="{line}" stroke-width="0.5" stroke-opacity="0.45" fill="none"/>')
        body += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{size}" fill="{dot_colour}"/>' for x, y in at.values()]
    text = lambda y, s, size, c="#2f4858": (
        f'<text x="{cx}" y="{y}" text-anchor="middle" font-size="{size}" fill="{c}">{s}</text>')
    body += [text(30, "The 240 roots of E8, from the icosahedron", 20),
             text(764, "Blue: the 120 symmetry quaternions (600-cell).  Red and gold: the same 120, divided by φ.", 14),
             text(786, "Coxeter-plane view with 600-cell edges. Float view of an exact construction. Not evidence.",
                  11, "#8a8172")]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 800" width="{w}" height="800" '
            f'font-family="Georgia, serif">\n<title>E8 from the icosahedron</title>\n'
            f'<rect width="100%" height="100%" fill="#fbf8f1"/>\n' + "\n".join(body) + "\n</svg>\n")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--write"]):
        print(__doc__)
        return 2
    doc = run()

    def save():
        RESULT.write_text(dumps(doc), encoding="utf-8")
        RENDER.write_text(svg(), encoding="utf-8")
    return gate.finish(dumps(doc), gate.not_pass(doc), save if argv else None)


if __name__ == "__main__":
    raise SystemExit(main())
