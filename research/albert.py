"""Experimental Albert algebra over the rational octonions.

Coordinates: three diagonal scalars, then eight coefficients each for
upper entries (0,1), (0,2), (1,2). Lower entries are conjugates.
B(x,y) = 2*(x Jordan y) has integral structure constants.
"""
from functools import lru_cache
from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
from pathlib import Path
import hashlib

from smc.exceptional.cayley_dickson import table, mul, conj, norm
from smc.exceptional.derivations import rank_exact
from smc.receipts import canonical_bytes, check, make_receipt
from smc.firewall import Claim, ClaimType, Evidence, EvidenceKind, claim_record

DIM = 27
PAIRS = ((0, 1), (0, 2), (1, 2))
ZERO = (Q(0),) * DIM
UNIT = (Q(1),)*3 + (Q(0),)*24


def element(values):
    values = tuple(values)
    if len(values) != DIM or any(type(v) not in (int, Q) for v in values):
        raise ValueError("expected 27 integer or Fraction coordinates")
    return tuple(map(Q, values))


def basis(i):
    if not 0 <= i < DIM:
        raise IndexError(i)
    return tuple(Q(j == i) for j in range(DIM))


def sparse_basis(i):
    if i < 3:
        return {(i, i, 0): 1}
    p, k = divmod(i - 3, 8)
    r, c = PAIRS[p]
    return {(r, c, k): 1, (c, r, k): 1 if k == 0 else -1}


def accumulate(out, key, value):
    value += out.get(key, 0)
    if value:
        out[key] = value
    else:
        out.pop(key, None)


@lru_cache(maxsize=1)
def structure():
    """Build B = XY+YX from signed octonion basis products."""
    T = table(3)
    rows = []
    for i in range(DIM):
        row = []
        for j in range(DIM):
            raw = {}
            for a, b in ((i, j), (j, i)):
                for (r, k, u), x in sparse_basis(a).items():
                    for (l, c, v), y in sparse_basis(b).items():
                        if k == l:
                            sign, w = T[u][v]
                            accumulate(raw, (r, c, w), x*y*sign)
            # Extract coordinates, then explicitly reconstruct to test closure.
            coeff = {k: raw.get((k,k,0), 0) for k in range(3)}
            for p, (r,c) in enumerate(PAIRS):
                for k in range(8):
                    coeff[3+8*p+k] = raw.get((r,c,k), 0)
            coeff = {k:v for k,v in coeff.items() if v}
            rebuilt = {}
            for k,v in coeff.items():
                for pos,s in sparse_basis(k).items():
                    accumulate(rebuilt, pos, v*s)
            if rebuilt != raw:
                raise ArithmeticError("Hermitian closure failure")
            row.append(tuple(sorted(coeff.items())))
        rows.append(tuple(row))
    return tuple(rows)


def jordan(x, y):
    x, y = element(x), element(y)
    T = structure()
    result = [Q(0)] * DIM
    for i,a in enumerate(x):
        if a:
            for j,b in enumerate(y):
                if b:
                    for k,c in T[i][j]:
                        result[k] += a*b*c/2
    return tuple(result)


def trace(x):
    return sum(element(x)[:3])


def scale(x, a):
    return tuple(a*v for v in x)


def add(*xs):
    return tuple(sum(v) for v in zip(*xs))


def determinant(x):
    """Cubic norm via cyclic trace of upper (01), upper (12), lower (20)."""
    x = element(x)
    a,b,c = x[:3]
    u,v,w = x[3:11], x[11:19], x[19:27]
    return a*b*c - a*norm(w) - b*norm(v) - c*norm(u) + 2*mul(mul(u,w),conj(v))[0]


def adjoint(x):
    x = element(x)
    x2 = jordan(x,x)
    t = trace(x)
    sigma = (t*t - trace(x2))/2
    return add(x2, scale(x,-t), scale(UNIT,sigma))


def projection(u):
    """Exact Cayley-plane point from (1,u,0); u is a rational octonion."""
    u = tuple(u)
    if len(u) != 8 or any(type(v) not in (int,Q) for v in u):
        raise ValueError("expected eight rational coordinates")
    u = tuple(map(Q,u))
    n = norm(u)
    return scale(element((1,n,0)+conj(u)+(0,)*16), 1/(1+n))


def exhaustive_jordan():
    """Polarize [L_x^2_J,L_x] in its cubic x dependence (L_x^2_J means
    multiplication by x Jordan x, not the square of L_x).
    Each unordered basis triple and each y basis vector is checked.
    B replaces Jordan multiplication; both sides acquire factor 8.
    """
    T = structure()
    # Cache the two nested B-products on basis vectors.
    @lru_cache(maxsize=None)
    def nested(i,j,k):
        out = {}
        for m,a in T[i][j]:
            for n,b in T[m][k]:
                accumulate(out,n,a*b)
        return tuple(out.items())
    count = 0
    for i,j,k in combinations_with_replacement(range(DIM),3):
        for l in range(DIM):
            out = {}
            for a,b,c in ((i,j,k),(j,k,i),(k,i,j)):
                for m,s in T[a][b]:
                    for n,t in T[c][l]:
                        for p,v in T[m][n]:
                            accumulate(out,p,s*t*v)
                    for n,t in nested(m,l,c):
                        accumulate(out,n,-s*t)
            count += 1
            if out:
                return False,count,[i,j,k,l]
    return True,count,None


def derivation_dimension():
    """Exact nullity of D(B(x,y)) - B(Dx,y) - B(x,Dy)."""
    T = structure()
    def rows():
        for i,j in combinations_with_replacement(range(DIM),2):
            eq = [{} for _ in range(DIM)]
            for m,s in T[i][j]:
                for a in range(DIM):
                    accumulate(eq[a],a*DIM+m,s)
            for a in range(DIM):
                for k,s in T[a][j]:
                    accumulate(eq[k],a*DIM+i,-s)
                for k,s in T[i][a]:
                    accumulate(eq[k],a*DIM+j,-s)
            yield from eq
    return DIM*DIM - rank_exact(rows(), DIM*DIM)


def receipt():
    T = structure()
    ok,count,failure = exhaustive_jordan()
    d = derivation_dimension()
    examples = [element(tuple((i*s+3)%11-5 for i in range(DIM))) for s in (1,2,3)]
    p = projection((1,2,0,1,0,0,0,0))
    checks = [
        check("unit", all(jordan(UNIT,basis(i)) == basis(i) for i in range(DIM))),
        check("commutativity", all(T[i][j]==T[j][i] for i,j in product(range(DIM),repeat=2))),
        check("jordan.polarized", ok, {"cases":count,"failure":failure}),
        check("derivations.dimension", d==52, {"computed":d}),
        check("adjoint.examples", all(jordan(x,adjoint(x))==scale(UNIT,determinant(x)) for x in examples)),
        check("projection.example", jordan(p,p)==p and trace(p)==1 and determinant(p)==0),
    ]
    c = Claim("EXM.ALBERT", ClaimType.COMPUTATIONAL,
              "Exact Albert construction: listed basis identity checks, derivation nullity and example invariants.",
              (Evidence(EvidenceKind.RECEIPT,"this experimental receipt"),))
    sources = [Path(__file__), Path(__file__).resolve().parents[1]/"smc/exceptional/cayley_dickson.py",
               Path(__file__).resolve().parents[1]/"smc/exceptional/derivations.py",
               Path(__file__).resolve().parents[1]/"smc/receipts.py",
               Path(__file__).resolve().parents[1]/"smc/firewall.py"]
    return make_receipt(object_id="EXM.ALBERT", domain="exceptional",
        claim=claim_record(c),
        implementation={"name":"research.albert","version":"0.1","source_hashes":
            {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}},
        spec={"field":"Q","coordinates":"diagonal, upper 01, upper 02, upper 12",
              "product":"(XY+YX)/2","scope":"experimental; outside v0.1 manifest"},
        checks=checks, invariants={"dimension":DIM,"derivation_dimension":d,
            "polarized_cases":count,"example_determinants":[determinant(x) for x in examples],
            "projection":p}, notes=["Adjoint and projection examples are finite tests, not universal proofs.",
            "Dimension 52 alone does not identify the derivation Lie algebra with F4.",
            "No independent reproduction, physical or theological claim."])


if __name__ == "__main__":
    r = receipt()
    print(canonical_bytes(r).decode("utf-8"))
    raise SystemExit(r["status"] != "PASS")
