"""Why the E8 Flower cannot bend: two arguments that share nothing.

    python -m research.lab.e8_rigid            # recompute and print the result (about ten seconds)
    python -m research.lab.e8_rigid --write    # rewrite the snapshot

1. Slides are the same thing as pairs of opposite "minuscule" vectors: non-zero u with e.u in {-1, 0, 1}
   for every root e.  docs/E8_RIGID.md proves this by hand for every root lattice.  Here they are counted.
2. For E8 alone, no theory: 243 spheres of the Flower and the points they pin down already have only the
   45 sphere-preserving motions.  Exact linear algebra; every rank is a rank modulo a prime, which can only
   be too small, so it can only overstate the number of motions.
"""
from __future__ import annotations

import sys
from itertools import combinations
from pathlib import Path

from research.lab import flower_dimensions as fd, gate, sriyantra as sy
from research.lab.flower_dimensions import add, dot, times

RESULT = Path(__file__).resolve().parents[1] / "results" / "e8_rigid_v0.1.json"
NAMES = fd.NAMES
PRIME, LIMB = 1009, 32          # up to 4000 products of two residues fit in a limb without a carry


# ------------------------------------------------------------ minuscule vectors
def coordinates(lat):
    """Every root in terms of the simple roots, as whole numbers."""
    out = {r: tuple(int(k == i) for k in range(lat.dim)) for i, r in enumerate(lat.simple)}
    front = list(lat.simple)
    roots = set(lat.roots)
    while front:
        r = front.pop()
        for s in lat.simple:
            up = add(r, s)
            if up in roots and up not in out:
                out[up] = add(out[r], out[s])
                front.append(up)
    out.update({times(-1, r): times(-1, c) for r, c in list(out.items())})
    return out


def minuscule(lat):
    """All non-zero u with e.u in {-1, 0, 1} for every root e, each given by its products with the simple roots."""
    found = [()]
    rows = set(coordinates(lat).values())
    for k in range(lat.dim):                             # add one simple root at a time
        ready = [c[:k + 1] for c in rows if any(c[:k + 1]) and not any(c[k + 1:])]
        found = [u for v in found for u in (v + (x,) for x in (-1, 0, 1)) if all(-1 <= dot(c, u) <= 1 for c in ready)]
    return [u for u in found if any(u)]


def determinant(lat):
    """Determinant of the lattice with roots of squared length 2: 1 means that it is its own dual."""
    m = [[2 * dot(a, b) // lat.norm for b in lat.simple] for a in lat.simple]
    last = 1
    for k in range(len(m) - 1):                          # Bareiss; the leading minors are positive
        for i in range(k + 1, len(m)):
            for j in range(k + 1, len(m)):
                m[i][j] = (m[i][j] * m[k][k] - m[i][k] * m[k][j]) // last
        last = m[k][k]
    return m[-1][-1]


# ------------------------------------------------------------ a finite piece of the Flower
def relations(members):
    """members: (sphere number, step from its centre to one point).  The steps are linearly dependent; each
    dependence sum x_i e_i = 0 gives sum x_i (e_i.L_i + rho_i) = 0, whatever the point's velocity is.
    Returns rows {column: value}, column (n+1) i + k for the k-th number of sphere i, last one rho."""
    n, frame, out = len(members[0][1]), {}, []
    for i, step in members:
        left, mix = [x % PRIME for x in step], {i: 1}
        for k in range(n):
            if left[k] and k in frame:
                f, (other, parts) = left[k], frame[k]
                left = [(x - f * y) % PRIME for x, y in zip(left, other)]
                for j, x in parts.items():
                    mix[j] = (mix.get(j, 0) - f * x) % PRIME
        k = next((k for k in range(n) if left[k]), None)
        if k is None:
            out.append(mix)
        else:
            inverse = pow(left[k], -1, PRIME)
            frame[k] = [x * inverse % PRIME for x in left], {j: x * inverse % PRIME for j, x in mix.items()}
    steps = dict(members)
    return len(frame) == n, [{(n + 1) * i + k: x * y % PRIME for i, x in mix.items() if x
                              for k, y in enumerate((*steps[i], 1)) if y % PRIME} for mix in out]


class Elimination:
    """Rank modulo PRIME of rows added one by one.  A row is one big integer with a limb for each column."""

    def __init__(self):
        self.pivots = {}

    def add(self, row):
        r, pivots = sum(x << LIMB * k for k, x in row.items()), self.pivots
        while r:
            top = (r.bit_length() - 1) // LIMB
            low = LIMB * top
            head = (r >> low) % PRIME
            if head and top not in pivots:
                scale = pow(head, -1, PRIME)
                data = r.to_bytes(LIMB // 8 * (top + 1), "little")
                step = LIMB // 8
                pivots[top] = int.from_bytes(b"".join(
                    (int.from_bytes(data[a:a + step], "little") * scale % PRIME).to_bytes(step, "little")
                    for a in range(0, len(data), step)), "little")
                return
            if head:
                r += (PRIME - head) * pivots[top]
            r &= (1 << low) - 1


def motions(lat, stages):
    """stages: lists of sphere centres, added one after another.  After each stage: how many motions do the
    spheres so far have, together with the points pinned by them?  Points on too few of the spheres to be
    pinned are left out.  Returns (motions, pinned points) for each stage."""
    elimination, members, out, count = Elimination(), {}, [], 0
    centres = [c for stage in stages for c in stage]
    for i, c in enumerate(centres):
        for r in lat.roots:
            members.setdefault(add(c, r), []).append((i, lat.dual(r)))
    for stage in stages:
        first, count, points = count, count + len(stage), 0
        for spheres in members.values():
            now = [m for m in spheres if m[0] < count]
            if len(now) > lat.dim:
                pinned, rows = relations(now)
                points += pinned
                for row in rows if pinned else ():
                    if max(row) >= (lat.dim + 1) * first:       # the others were used in an earlier stage
                        elimination.add(row)
        out.append(((lat.dim + 1) * count - len(elimination.pivots), points))
    return out


def second_shell(lat):
    """Lattice points at squared distance 2 (neighbours are at 1), one from each opposite pair."""
    return sorted({max(p, times(-1, p)) for a, b in combinations(lat.roots, 2) if dot(a, b) == 0 for p in [add(a, b)]})


def edge_motion_holds(lat, u):
    """The motion of the 241-sphere piece that is not sphere-preserving.  With roots of squared length 2:
    the middle moves by 2u, its neighbours stay, a point p of the second shell moves by (p.u)p - 2u.
    A sphere round a neighbour c has L = 2(c.u)c and rho = 2(c.u); the sphere round the middle has L = rho = 0."""
    half = lat.norm // 2                                 # the coordinates are scaled: a.b means dot(a, b) / half
    zero = (0,) * len(u)

    def velocity(p):
        size = dot(p, p) // half
        if size == 4:
            return add(times(dot(p, u), p), times(-2 * half, u))
        return times(2 * half, u) if size == 0 else zero
    if any(dot(r, velocity(r)) for r in lat.roots):
        return False
    return all(dot(r, velocity(add(c, r))) == 2 * dot(c, u) * (dot(r, c) + half)
               for c in lat.roots for r in lat.roots if dot(c, r) in (-2 * half, -half, 0))


# ------------------------------------------------------------ results
def run():
    lattices, checks = {}, {}
    for name in NAMES:
        lat = fd.Lattice(name)
        us, det = minuscule(lat), determinant(lat)
        lattices[name] = {"determinant": det, "minuscule_vectors": len(us), "slides": len(us) // 2}
        checks[name] = {
            "minuscule_vectors_come_in_opposite_pairs": {times(-1, u) for u in us} == set(us),
            "as_many_pairs_as_slides_found_by_parity": len(us) == 2 * len(lat.slices()[0]),
            "none_exactly_when_the_lattice_is_its_own_dual": (det == 1) == (not us)}
    middle = lambda lat: [(0,) * len(lat.roots[0])]
    e7, e8 = fd.Lattice("E7"), fd.Lattice("E8")
    seven, = motions(e7, [middle(e7) + e7.roots])
    shell = second_shell(e8)
    eight = motions(e8, [middle(e8) + e8.roots, shell[:1], shell[1:2]])
    pieces = {name: {"motions": m, "pinned_points": points} for name, (m, points) in
              zip(("E7, 127 spheres", "E8, 241 spheres", "E8, 242 spheres", "E8, 243 spheres"), [seven, *eight])}
    checks["pieces"] = {
        "E7_has_36_and_28": seven[0] == 36 + 28,
        "E8_has_45_and_8_at_the_edge": eight[0] == (45 + 8, 1 + 240 + 2160),
        "the_8_are_the_edge_motions": all(edge_motion_holds(e8, r) for r in e8.simple),
        "one_more_sphere_leaves_1_of_them": eight[1][0] == 45 + 1,
        "two_more_spheres_leave_none": eight[2] == (45, 1 + 240 + 2160)}
    return {
        "object_id": "LAB.E8.RIGID", "version": "0.1", "standing": "RESEARCH_SNAPSHOT_NOT_A_RECEIPT",
        "claim_type": "MATH", "lattices": lattices, "motions_of_pieces": pieces, "checks": checks,
        "status": "PASS" if all(v is True for c in checks.values() for v in c.values()) else "FAIL",
        "does_not_establish": [
            "the hand arguments in docs/E8_RIGID.md, which no mathematician has reviewed",
            "novelty: only a limited search was made, and most ingredients are known",
            "anything about lattices other than root lattices",
            "any theological or physical claim", "independent reproduction (R2)"],
    }


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--write"]):
        print(__doc__)
        return 2
    doc = run()

    def save():
        RESULT.write_text(sy.dumps(doc), encoding="utf-8")
    return gate.finish(sy.dumps(doc), gate.not_pass(doc), save if argv else None)


if __name__ == "__main__":
    raise SystemExit(main())
