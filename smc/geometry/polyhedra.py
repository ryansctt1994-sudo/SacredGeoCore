"""SGC.PLATONIC - the five Platonic solids, exactly, over Q(sqrt5).

For each solid the kernel is given only a vertex set.  Faces are *derived* by
exact convex-hull enumeration (supporting planes through vertex triples), edges
are derived as vertex pairs shared by exactly two faces, and then Euler's
formula, Schlafli symbol, metric regularity and duality are checked.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product

from ..exact import PHI, Q5
from ..receipts import check


def V(*c):
    return tuple(Q5.coerce(x) for x in c)


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def crs(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def cyc(p):
    """The three cyclic permutations of a coordinate triple."""
    return [p, (p[1], p[2], p[0]), (p[2], p[0], p[1])]


def solid_vertices(name: str):
    inv_phi = PHI - 1
    if name == "tetrahedron":
        return [V(1, 1, 1), V(1, -1, -1), V(-1, 1, -1), V(-1, -1, 1)]
    if name == "cube":
        return [V(*s) for s in product((1, -1), repeat=3)]
    if name == "octahedron":
        return [V(*c) for s in (1, -1) for c in cyc((s, 0, 0))]
    if name == "icosahedron":
        return [V(*c) for a, b in product((1, -1), repeat=2) for c in cyc((0, a, b * PHI))]
    if name == "dodecahedron":
        pts = [V(*s) for s in product((1, -1), repeat=3)]
        pts += [V(*c) for a, b in product((1, -1), repeat=2) for c in cyc((0, a * inv_phi, b * PHI))]
        return pts
    raise KeyError(name)


SOLIDS = ["tetrahedron", "cube", "octahedron", "dodecahedron", "icosahedron"]
DUAL_NAME = {"tetrahedron": "tetrahedron", "cube": "octahedron", "octahedron": "cube",
             "dodecahedron": "icosahedron", "icosahedron": "dodecahedron"}


def hull_faces(pts):
    """Exact face enumeration of the convex hull of ``pts`` (all points are
    assumed to be hull vertices, which is checked separately)."""
    faces = set()
    for i, j, k in combinations(range(len(pts)), 3):
        n = crs(sub(pts[j], pts[i]), sub(pts[k], pts[i]))
        if all(c == 0 for c in n):
            continue
        signs = [dot(n, sub(p, pts[i])).sign() for p in pts]
        if all(s <= 0 for s in signs) or all(s >= 0 for s in signs):
            faces.add(frozenset(m for m, s in enumerate(signs) if s == 0))
    return sorted(faces, key=sorted)


def edges_from_faces(n, faces):
    return sorted(
        (a, b) for a, b in combinations(range(n), 2)
        if sum(1 for f in faces if a in f and b in f) == 2
    )


def centroid(pts, idx):
    m = Fraction(1, len(idx))
    return tuple(sum((pts[i][c] for i in idx), Q5.zero()) * m for c in range(3))


def analyse(pts):
    faces = hull_faces(pts)
    edges = edges_from_faces(len(pts), faces)
    Vn, En, Fn = len(pts), len(edges), len(faces)
    face_sizes = sorted({len(f) for f in faces})
    degrees = sorted({sum(1 for e in edges if v in e) for v in range(Vn)})
    return {"pts": pts, "faces": faces, "edges": edges, "V": Vn, "E": En, "F": Fn,
            "face_sizes": face_sizes, "degrees": degrees}


def metric_checks(a, prefix):
    pts, faces, edges = a["pts"], a["faces"], a["edges"]
    L = lambda u, v: dot(sub(pts[u], pts[v]), sub(pts[u], pts[v]))
    e0 = L(*edges[0])
    out = [check(f"{prefix}.equal_edges", all(L(*e) == e0 for e in edges))]
    ctr = centroid(pts, range(len(pts)))
    r0 = dot(sub(pts[0], ctr), sub(pts[0], ctr))
    out.append(check(f"{prefix}.vertices_on_sphere", all(dot(sub(p, ctr), sub(p, ctr)) == r0 for p in pts)))
    # a cyclic polygon with equal sides is regular: check each face is cyclic
    # (equidistant from its centroid) - side equality is covered by equal_edges.
    cyclic = True
    for f in faces:
        c = centroid(pts, sorted(f))
        r = [dot(sub(pts[i], c), sub(pts[i], c)) for i in f]
        cyclic = cyclic and all(x == r[0] for x in r)
    out.append(check(f"{prefix}.faces_regular", cyclic, "faces cyclic + equal edges => regular polygons"))
    out.append(check(f"{prefix}.all_points_are_vertices",
                     all(any(i in f for f in faces) for i in range(len(pts)))))
    return out, e0


def verify_solid(name):
    a = analyse(solid_vertices(name))
    checks = [
        check(f"{name}.euler_characteristic", a["V"] - a["E"] + a["F"] == 2, f"V-E+F = {a['V']}-{a['E']}+{a['F']}"),
        check(f"{name}.uniform_faces", len(a["face_sizes"]) == 1),
        check(f"{name}.uniform_vertex_degree", len(a["degrees"]) == 1),
    ]
    mc, e0 = metric_checks(a, name)
    checks += mc
    # duality: face centroids span the dual solid
    dual_pts = [centroid(a["pts"], sorted(f)) for f in a["faces"]]
    d = analyse(dual_pts)
    p, q = a["face_sizes"][0], a["degrees"][0]
    checks.append(check(f"{name}.dual_counts_swap", (d["V"], d["E"], d["F"]) == (a["F"], a["E"], a["V"])))
    checks.append(check(f"{name}.dual_schlafli_reversed", (d["face_sizes"], d["degrees"]) == ([q], [p]),
                        f"{{{p},{q}}} -> {{{q},{p}}} = {DUAL_NAME[name]}"))
    dmc, _ = metric_checks(d, f"{name}.dual")
    checks += dmc
    inv = {"V": a["V"], "E": a["E"], "F": a["F"], "schlafli": [p, q],
           "dual": {"V": d["V"], "E": d["E"], "F": d["F"], "schlafli": [d["face_sizes"][0], d["degrees"][0]]}}
    return checks, inv, a


def schlafli_enumeration(bound=50):
    """All {p,q}, p,q >= 3, with (p-2)(q-2) < 4 (equivalently 1/p + 1/q > 1/2,
    the angle-defect condition at a vertex).  The search bound is justified:
    p >= 6 gives (p-2)(q-2) >= 4 for every q >= 3, and symmetrically for q."""
    return [(p, q) for p in range(3, bound) for q in range(3, bound) if (p - 2) * (q - 2) < 4]


def verify():
    checks, inv = [], {}
    for name in SOLIDS:
        c, i, _ = verify_solid(name)
        checks += c
        inv[name] = i
    sols = schlafli_enumeration()
    found = sorted(tuple(v["schlafli"]) for v in inv.values())
    checks.append(check("classification.exactly_five_schlafli", sols == sorted(found) and len(sols) == 5,
                        f"{sols}"))
    inv["schlafli_solutions"] = [list(s) for s in sols]
    return checks, inv, None
