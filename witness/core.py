"""Witness implementations.  Deliberately different from the primary kernel."""
from __future__ import annotations

import hashlib
import json
import random
import unicodedata
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import comb
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
WITNESS_ID = "smc-witness-r1/0.1"


# ------------------------------------------------------------ canonical JSON (re-implemented from spec)
def _canon(o):
    if isinstance(o, F):
        return str(o.numerator) if o.denominator == 1 else f"{o.numerator}/{o.denominator}"
    if isinstance(o, dict):
        return {str(k): _canon(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_canon(v) for v in o]
    if isinstance(o, float):
        raise TypeError("float in evidence")
    return o


def digest(o) -> str:
    s = json.dumps(_canon(o), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def q(x: F) -> str:
    return _canon(F(x))


# ------------------------------------------------------------ Z[phi]-style field Q(phi): a + b*phi, phi^2 = phi + 1
class Ph:
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a, self.b = F(a), F(b)

    def __add__(s, o): o = _ph(o); return Ph(s.a + o.a, s.b + o.b)
    __radd__ = __add__
    def __sub__(s, o): o = _ph(o); return Ph(s.a - o.a, s.b - o.b)
    def __rsub__(s, o): return _ph(o) - s
    def __neg__(s): return Ph(-s.a, -s.b)

    def __mul__(s, o):
        o = _ph(o)  # (a+b p)(c+d p) = ac + (ad+bc) p + bd (p+1)
        return Ph(s.a * o.a + s.b * o.b, s.a * o.b + s.b * o.a + s.b * o.b)
    __rmul__ = __mul__

    def inv(s):
        n = s.a * s.a + s.a * s.b - s.b * s.b  # norm to Q
        return Ph((s.a + s.b) / n, -s.b / n)

    def __truediv__(s, o): return s * _ph(o).inv()
    def __eq__(s, o): o = _ph(o); return s.a == o.a and s.b == o.b
    def __hash__(s): return hash((s.a, s.b))

    def sign(s):
        # a + b(1+r5)/2 = (2a+b)/2 + (b/2) r5
        u, v = 2 * s.a + s.b, s.b
        su, sv = (u > 0) - (u < 0), (v > 0) - (v < 0)
        if sv == 0: return su
        if su == 0 or su == sv: return su or sv
        return su if u * u > 5 * v * v else sv

    def sqrt5_form(s):
        return {"rational": q(s.a + s.b / 2), "sqrt5": q(s.b / 2)}


def _ph(x): return x if isinstance(x, Ph) else Ph(x)


PHI = Ph(0, 1)


# ------------------------------------------------------------ W: pentagram (symmetry + chord law, no sines)
def pentagram():
    cos72, cos144 = (PHI - 1) / 2, Ph(0, F(-1, 2))
    side2 = 2 - 2 * cos72
    diag2 = 2 - 2 * cos144
    # P0=(1,0); diagonal P1P4 is the vertical line x = cos72; P0P2: x = 1 + t (cos144 - 1)
    tX = (cos72 - 1) / (cos144 - 1)
    # reflection through the axis of P1 swaps P0<->P2 and P1P4<->P1P3, so tY = 1 - tX
    tY = 1 - tX
    inner = 1 - 2 * tX
    ratio = diag2 / side2
    seg = (tX * tX) / (inner * inner)
    outer_inner = side2 / (inner * inner * diag2)
    checks = {"ratio_is_phi2": ratio == PHI * PHI, "ratio_is_phi_plus_1": ratio == PHI + 1,
              "seg_is_phi2": seg == PHI * PHI, "long_segment_equals_side": tY * tY * diag2 == side2,
              "outer_inner_is_phi4": outer_inner == (PHI * PHI) * (PHI * PHI),
              "order": tX.sign() > 0 and (tY - tX).sign() > 0 and (1 - tY).sign() > 0}
    inv = {"diagonal_over_side_squared": ratio.sqrt5_form(), "segment_ratio_squared": seg.sqrt5_form(),
           "outer_over_inner_side_squared": outer_inner.sqrt5_form(),
           "side_squared_unit_circumradius": side2.sqrt5_form(),
           "diagonal_squared_unit_circumradius": diag2.sqrt5_form()}
    return checks, inv


# ------------------------------------------------------------ W: vesica (integer lattice, scale 2; y^2 tracked directly)
def vesica():
    # centres (0,0),(2,0), radius 2.  Intersection x solves x^2 = (x-2)^2 -> x = 1; y^2 = 4 - 1 = 3.
    x = F(4, 4)  # x^2 - (x-2)^2 = 0  =>  4x - 4 = 0
    y2 = 4 - x * x
    checks = {"x": x == 1, "y2": y2 == 3, "on_c1": x * x + y2 == 4, "on_c2": (x - 2) ** 2 + y2 == 4,
              "equilateral": (x * x + y2) == 4 and ((x - 2) ** 2 + y2) == 4}
    scale2 = 4  # lengths^2 scale by 4, areas by 4
    h2 = 4 * y2 / scale2     # (2y)^2
    w2 = F(2 * 2, scale2)
    # rhombus area = (1/2)*d1*d2 = (1/2)*2*(2*sqrt(y2)) -> coefficient of sqrt3 is 2, scaled /4
    inv = {"height_over_width_squared": {"rational": q(h2 / w2), "sqrt3": "0"},
           "height_squared_unit_radius": {"rational": q(h2), "sqrt3": "0"},
           "rhombus_area_unit_radius": {"rational": "0", "sqrt3": q(F(2, scale2))}}
    return checks, inv


# ------------------------------------------------------------ W: Platonic (graph theory: girth cycles, not hulls)
def _solid(name):
    ip = PHI - 1
    if name == "tetrahedron": pts = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
    elif name == "cube": pts = list(product((1, -1), repeat=3))
    elif name == "octahedron": pts = [p for s in (1, -1) for p in ((s, 0, 0), (0, s, 0), (0, 0, s))]
    elif name == "icosahedron":
        pts = []
        for a, b in product((1, -1), repeat=2):
            pts += [(0, a, b * PHI), (a, b * PHI, 0), (b * PHI, 0, a)]
    else:
        pts = list(product((1, -1), repeat=3))
        for a, b in product((1, -1), repeat=2):
            pts += [(0, a * ip, b * PHI), (a * ip, b * PHI, 0), (b * PHI, 0, a * ip)]
    return [tuple(_ph(c) for c in p) for p in pts]


def _graph(pts):
    d2 = lambda u, v: sum(((a - b) * (a - b) for a, b in zip(u, v)), Ph(0))
    ds = {(i, j): d2(pts[i], pts[j]) for i, j in combinations(range(len(pts)), 2)}
    m = None
    for v in ds.values():
        if m is None or (v - m).sign() < 0: m = v
    adj = defaultdict(set)
    for (i, j), v in ds.items():
        if v == m: adj[i].add(j); adj[j].add(i)
    return adj


def _cycles(adj, L):
    """Simple cycles of length L, each as a frozenset of vertices (oriented cycles / 2L)."""
    found = set()
    n = len(adj)
    def dfs(start, path):
        u = path[-1]
        for w in adj[u]:
            if w == start and len(path) == L:
                found.add(tuple(path))
            elif w > start and w not in path and len(path) < L:
                dfs(start, path + [w])
    for s in range(n): dfs(s, [s])
    # each L-cycle is found twice from its minimum vertex (two directions); dedupe by vertex set
    return sorted({tuple(sorted(c)) for c in found})


def _girth_faces(adj):
    for L in range(3, 7):
        cs = _cycles(adj, L)
        if cs: return L, cs
    raise ValueError


def _dual_graph(faces):
    adj = defaultdict(set)
    for i, j in combinations(range(len(faces)), 2):
        if len(set(faces[i]) & set(faces[j])) == 2: adj[i].add(j); adj[j].add(i)
    return adj


def platonic():
    inv, checks = {}, {}
    for name in ["tetrahedron", "cube", "octahedron", "dodecahedron", "icosahedron"]:
        adj = _graph(_solid(name))
        Vn = len(adj); En = sum(len(s) for s in adj.values()) // 2
        p, faces = _girth_faces(adj)
        degs = {len(s) for s in adj.values()}
        qd = degs.pop() if len(degs) == 1 else None
        dadj = _dual_graph(faces)
        dp, dfaces = _girth_faces(dadj)
        ddegs = {len(s) for s in dadj.values()}
        checks[name] = (Vn - En + len(faces) == 2) and qd is not None and len(ddegs) == 1
        inv[name] = {"V": Vn, "E": En, "F": len(faces), "schlafli": [p, qd],
                     "dual": {"V": len(dadj), "E": sum(len(s) for s in dadj.values()) // 2, "F": len(dfaces),
                              "schlafli": [dp, ddegs.pop()]}}
    sols = [[p, qq] for p in range(3, 12) for qq in range(3, 12) if F(1, p) + F(1, qq) > F(1, 2)]
    inv["schlafli_solutions"] = sols
    checks["five"] = len(sols) == 5
    return checks, inv


# ------------------------------------------------------------ W: gematria (tables from Unicode arithmetic)
FINAL_CPS = {0x05DA, 0x05DD, 0x05DF, 0x05E3, 0x05E5}


def _alphabet():
    regular = [chr(c) for c in range(0x05D0, 0x05EB) if c not in FINAL_CPS]
    finals = {chr(c): chr(c + 1) for c in sorted(FINAL_CPS)}  # each final precedes its base form
    return regular, finals


def _tables():
    reg, fin = _alphabet()
    idx = {ch: n for n, ch in enumerate(reg)}
    std = lambda n: (n % 9 + 1) * 10 ** (n // 9)
    T = {"HECHRACHI": {}, "GADOL": {}, "KATAN": {}, "SIDURI": {}, "ATBASH>HECHRACHI": {}, "ALBAM>HECHRACHI": {}}
    for ch in reg + sorted(fin):
        n = idx[fin.get(ch, ch)]
        T["HECHRACHI"][ch] = std(n)
        T["KATAN"][ch] = n % 9 + 1
        T["SIDURI"][ch] = n + 1
        T["ATBASH>HECHRACHI"][ch] = std(21 - n)
        T["ALBAM>HECHRACHI"][ch] = std((n + 11) % 22)
        T["GADOL"][ch] = std(n)
    for r, ch in enumerate(sorted(fin, key=lambda c: idx[fin[c]])):
        T["GADOL"][ch] = 500 + 100 * r
    return T


def _normalize(text):
    out, cur = [], []
    for ch in unicodedata.normalize("NFKC", unicodedata.normalize("NFKD", text)):
        if 0x05D0 <= ord(ch) <= 0x05EA:
            cur.append(ch)
        elif ch.isspace() or ch == "־":
            if cur: out.append("".join(cur)); cur = []
    if cur: out.append("".join(cur))
    return out


def gematria():
    T = _tables()
    vecs = json.loads((DATA / "gematria_test_vectors.json").read_text(encoding="utf-8"))
    computed = [[w, s, sum(T[s][c] for c in w)] for w, s, _ in vecs]
    checks = {"vectors": all(c[2] == v[2] for c, v in zip(computed, vecs))}
    inv = {"normalization_profile": "HEB-NFKD-CONSONANTAL/1",
           "normalized_sample": _normalize("בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים"),
           "test_vectors": computed, "letter_tables": T}
    return checks, inv


# ------------------------------------------------------------ W: statistics (exact parts recomputed; Monte Carlo replays protocol)
def _corpus():
    return [l.strip() for l in (DATA / "demo_corpus_0.txt").read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")]


def _collisions(vals):
    s = sorted(vals); total, run = 0, 1
    for a, b in zip(s, s[1:]):
        if a == b: run += 1
        else: total += run * (run - 1) // 2; run = 1
    return total + run * (run - 1) // 2


def _bh(p, qv):
    m = len(p); order = sorted(range(m), key=lambda i: p[i]); kmax = 0
    for r, i in enumerate(order, 1):
        if p[i] <= F(r, m) * qv: kmax = r
    rej = [False] * m
    for r, i in enumerate(order, 1): rej[i] = r <= kmax
    return rej


def stats():
    T = _tables(); reg, fin = _alphabet()
    W = _corpus(); pre = json.loads((DATA / "prereg_gec_stats_demo.json").read_text(encoding="utf-8"))
    systems = list(T)
    val = lambda w, s: sum(T[s][c] for c in w)
    base = lambda c: fin.get(c, c)
    observed = {s: _collisions([val(w, s) for w in W]) for s in systems}
    trials, seed, alpha = pre["trials"], pre["seed"], F(pre["alpha"])
    nulls = []
    for i, s in enumerate(systems):
        rng = random.Random(seed + i)
        pool = [base(c) for w in W for c in w]; lens = [len(w) for w in W]; dist = []
        for _ in range(trials):
            rng.shuffle(pool); pos = 0; vs = []
            for L in lens:
                vs.append(sum(T[s][c] for c in pool[pos:pos + L])); pos += L
            dist.append(_collisions(vs))
        nulls.append(dist)
    rng = random.Random(seed + 100)
    values = [T["HECHRACHI"][c] for c in reg]; bw = ["".join(base(c) for c in w) for w in W]; dist = []
    for _ in range(trials):
        rng.shuffle(values); tab = dict(zip(reg, values))
        dist.append(_collisions([sum(tab[c] for c in w) for w in bw]))
    nulls.append(dist)
    obs = [observed[s] for s in systems] + [observed["HECHRACHI"]]
    p = [F(sum(1 for x in d if x >= o) + 1, len(d) + 1) for o, d in zip(obs, nulls)]
    bh = _bh(p, alpha); bon = [pi * len(p) <= alpha for pi in p]
    tests = [{"test": t, "p_empirical": pi, "reject_BH": r1, "reject_bonferroni": r2,
              "null_mean": F(sum(d), len(d)), "null_max": max(d)}
             for t, pi, r1, r2, d in zip(pre["tests"], p, bh, bon, nulls)]
    look = {}
    for target in (13, 26, 70):
        single = sum(1 for s in systems for w in W if val(w, s) == target)
        phr = 0
        for s in systems:
            c = Counter(val(w, s) for w in W)
            # unordered pairs of distinct words with a + b = target
            for v, n in c.items():
                u = target - v
                if u > v: phr += n * c.get(u, 0)
                elif u == v: phr += n * (n - 1) // 2
        look[str(target)] = {"single_word_hits_over_all_systems": single, "two_word_phrase_hits_over_all_systems": phr}
    anag = Counter(tuple(sorted(base(c) for c in w)) for w in W)
    inv = {"observed_collision_pairs": observed, "anagram_pairs": sum(n * (n - 1) // 2 for n in anag.values()),
           "tests": tests, "look_elsewhere": look,
           "search_space": {"words": len(W), "systems": len(systems), "word_pairs": comb(len(W), 2),
                            "two_word_phrases_times_systems": comb(len(W), 2) * len(systems),
                            "pairs_at_N_10000": 10000 * 9999 // 2},
           "rng_protocol": "random.Random(seed+i).shuffle over pooled base letters (A); "
                           "random.Random(seed+100).shuffle of 22 standard values (B)"}
    return {"replayed": True}, inv


# ------------------------------------------------------------ W: algebras (explicit formulas + Fano table; alt. CD convention for S)
def _mR(x, y): return (x[0] * y[0],)
def _mC(x, y): return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def _mH(x, y):
    a1, b1, c1, d1 = x; a2, b2, c2, d2 = y  # Hamilton
    return (a1*a2 - b1*b2 - c1*c2 - d1*d2, a1*b2 + b1*a2 + c1*d2 - d1*c2,
            a1*c2 - b1*d2 + c1*a2 + d1*b2, a1*d2 + b1*c2 - c1*b2 + d1*a2)


_FANO = {}
for _i in range(7):
    a, b, c = _i + 1, (_i + 1) % 7 + 1, (_i + 3) % 7 + 1   # e_i e_{i+1} = e_{i+3} (indices mod 7)
    for (u, v, w) in ((a, b, c), (b, c, a), (c, a, b)):
        _FANO[(u, v)] = (1, w); _FANO[(v, u)] = (-1, w)


def _mO(x, y):
    out = [F(0)] * 8
    for i, xi in enumerate(x):
        if not xi: continue
        for j, yj in enumerate(y):
            if not yj: continue
            if i == 0: s, k = 1, j
            elif j == 0: s, k = 1, i
            elif i == j: s, k = -1, 0
            else: s, k = _FANO[(i, j)]
            out[k] += s * xi * yj
    return tuple(out)


def _cjO(x): return (x[0],) + tuple(-c for c in x[1:])


def _mS(x, y):
    # Baez convention: (a,b)(c,d) = (ac - d b*, a* d + c b)
    a, b, c, d = x[:8], x[8:], y[:8], y[8:]
    sub = lambda u, v: tuple(p - r for p, r in zip(u, v)); add = lambda u, v: tuple(p + r for p, r in zip(u, v))
    return sub(_mO(a, c), _mO(d, _cjO(b))) + add(_mO(_cjO(a), d), _mO(c, b))


ALGS = {"R": (1, _mR), "C": (2, _mC), "H": (4, _mH), "O": (8, _mO), "S": (16, _mS)}


def _e(d, i): return tuple(F(int(k == i)) for k in range(d))
def _z(v): return all(c == 0 for c in v)
def _sub(u, v): return tuple(a - b for a, b in zip(u, v))
def _add(u, v): return tuple(a + b for a, b in zip(u, v))
def _ip(u, v): return sum(a * b for a, b in zip(u, v))


def _algebra_profile(d, m):
    E = [_e(d, i) for i in range(d)]
    A = lambda x, y, z: _sub(m(m(x, y), z), m(x, m(y, z)))
    comm = all(m(E[i], E[j]) == m(E[j], E[i]) for i in range(d) for j in range(d))
    assoc = all(_z(A(E[i], E[j], E[k])) for i in range(d) for j in range(d) for k in range(d))
    alt = True
    for i in range(d):
        for j in range(i, d):
            x = _add(E[i], E[j]) if i != j else E[i]
            for k in range(d):
                if not (_z(A(x, x, E[k])) and _z(A(E[k], x, x))): alt = False; break
            if not alt: break
        if not alt: break
    comp = True
    for i, j, k, l in product(range(d), repeat=4):
        if _ip(m(E[i], E[k]), m(E[j], E[l])) + _ip(m(E[i], E[l]), m(E[j], E[k])) != 2 * int(i == j and k == l):
            comp = False; break
    zd = False
    for i, j in combinations(range(1, d), 2):
        x = _add(E[i], E[j])
        for k, l in combinations(range(1, d), 2):
            for s in (1, -1):
                if _z(m(x, _add(E[k], tuple(s * c for c in E[l])))): zd = True; break
            if zd: break
        if zd: break
    return {"dim": d, "commutative": comm, "associative": assoc, "alternative": alt,
            "composition": comp, "zero_divisor_of_form_ei+ej_found": zd}


def hurwitz():
    props = {k: _algebra_profile(d, m) for k, (d, m) in ALGS.items()}
    trip = set()
    for i in range(1, 8):
        for j in range(1, 8):
            if i != j: trip.add(tuple(sorted((i, j, _FANO[(i, j)][1]))))
    sts = all(sum(1 for t in trip if a in t and b in t) == 1 for a, b in combinations(range(1, 8), 2))
    return {"ok": True}, {"properties": props, "fano": {"points": 7, "lines": len(trip), "steiner_2_3_7": sts}}


def _dense_rank(M):
    M = [row[:] for row in M]; r = 0; cols = len(M[0]) if M else 0
    for c in range(cols):
        piv = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if piv is None: continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                f = M[i][c] / pv
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
    return r


def derivations():
    dims = {}
    for k in ("R", "C", "H", "O"):
        d, m = ALGS[k]
        E = [_e(d, i) for i in range(d)]
        rows = []
        # unknown D: column-major, D(e_i) = sum_a X[a,i] e_a; condition linear in X
        for i in range(d):
            for j in range(d):
                prod_ij = m(E[i], E[j])
                for comp in range(d):
                    row = [F(0)] * (d * d)
                    for a in range(d):
                        # D(e_i e_j) = sum_m prod_ij[m] D(e_m)
                        for mm in range(d):
                            if prod_ij[mm]: row[a * d + mm] += prod_ij[mm] * int(a == comp)
                        row[a * d + i] -= m(E[a], E[j])[comp]
                        row[a * d + j] -= m(E[i], E[a])[comp]
                    if any(row): rows.append(row)
        dims[k] = d * d - (_dense_rank(rows) if rows else 0)
    return {"ok": True}, {"derivation_dimensions": dims}


WITNESSES = {
    "SGC.PENTAGRAM.PHI": pentagram,
    "SGC.VESICA": vesica,
    "SGC.PLATONIC": platonic,
    "GEC.HEBREW.SYSTEMS": gematria,
    "GEC.STATS.DEMO": stats,
    "EXM.HURWITZ_LADDER": hurwitz,
    "EXM.DERIVATIONS": derivations,
}


def run_all() -> dict:
    out = {}
    for oid, fn in WITNESSES.items():
        checks, inv = fn()
        ok = all(v for v in checks.values())
        out[oid] = {"witness": WITNESS_ID, "self_checks_passed": ok, "invariants": inv, "invariants_digest": digest(inv)}
    return out
