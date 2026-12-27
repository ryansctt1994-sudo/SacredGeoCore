"""The Flower of Life in higher dimensions: which ones bend?

    python -m research.lab.flower_dimensions            # recompute and print the result
    python -m research.lab.flower_dimensions --write    # rewrite the snapshot and SVG

Take a root lattice (A_n, D_n, E6, E7, E8).  Round every lattice point put the sphere through
its nearest neighbours.  A motion moves points and spheres, to first order, so that every
sphere keeps its points.  docs/FLOWER_DIMENSIONS.md proves that from dimension 3 up the only
motions are the sphere-preserving maps and one slide for each way to cut the lattice into flat
layers with all neighbours in the same or the next layer.  This file counts those ways, checks
the finite facts used in the proof, compares with direct counts on patches, and checks that
every slide is a real bend.  Exact arithmetic; floats appear only in the SVG.
"""
from __future__ import annotations

import sys
from fractions import Fraction as F
from itertools import combinations, product
from math import cos, pi, sin, sqrt
from pathlib import Path

from research.lab import gate, sriyantra as sy
from research.lab.explorations import PRIME, rank

RESEARCH = Path(__file__).resolve().parents[1]
RESULT = RESEARCH / "results" / "flower_dimensions_v0.1.json"
RENDER = RESEARCH / "renders" / "flower_dimensions.svg"
NAMES = ("A2", "A3", "A4", "A5", "D4", "D5", "D6", "E6", "E7", "E8")
# lattice: largest squared distance of a sphere centre from the middle, in units of a neighbour
PATCHES = {"A3": 1, "A4": 2, "D4": 1, "D5": 1, "E6": 1}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def times(k, a):
    return tuple(k * x for x in a)


def as_row(v):
    return dict(enumerate(v))


class Lattice:
    """Roots with integer coordinates (doubled for E6, E7, E8), simple roots, and for every
    root its simple-root coordinates modulo 2, packed in a bit mask."""

    def __init__(self, name):
        kind, n = name[0], int(name[1:])
        self.dim = n
        unit = lambda i, m, s=1: tuple(s * (k == i) for k in range(m))
        if kind == "A":
            roots = [add(unit(i, n + 1), unit(j, n + 1, -1)) for i in range(n + 1) for j in range(n + 1) if i != j]
        else:
            m = n if kind == "D" else 8
            roots = [add(unit(i, m, s), unit(j, m, t)) for i, j in combinations(range(m), 2)
                     for s in (1, -1) for t in (1, -1)]
        if kind == "E":
            roots = [times(2, r) for r in roots] + [s for s in product((1, -1), repeat=8) if s.count(-1) % 2 == 0]
            if n <= 7:
                roots = [r for r in roots if r[6] + r[7] == 0]
            if n == 6:
                roots = [r for r in roots if r[5] == r[6]]
        self.roots, self.norm = sorted(roots), dot(roots[0], roots[0])
        height = [37 ** k for k in range(len(roots[0]))]
        positive = sorted((r for r in roots if dot(r, height) > 0), key=lambda r: dot(r, height))
        known = set(positive)
        self.simple = [r for r in positive
                       if not any(add(r, times(-1, s)) in known for s in positive if s != r)]
        self.mask = {r: 1 << k for k, r in enumerate(self.simple)}
        for r in positive:
            if r not in self.mask:
                self.mask[r] = next(self.mask[s] ^ self.mask[d] for s in self.simple
                                    for d in [add(r, times(-1, s))] if d in self.mask)
        self.mask.update({times(-1, r): m for r, m in self.mask.items()})

    def dual(self, v):
        """Coordinates that are linear in v and faithful on the span of the roots."""
        return tuple(dot(v, s) for s in self.simple)

    def slices(self):
        """Every way to call lattice points even or odd (additively, not all even) for which the
        even roots lie in a hyperplane.  Returns (parity mask, normal vector) with the normal
        scaled to be 1 or -1 on every odd root, and also the smallest rank of the even roots."""
        out, least = [], self.dim
        for chi in range(1, 1 << self.dim):
            even = [r for r in self.roots if not (self.mask[r] & chi).bit_count() % 2]
            size = rank([as_row(r) for r in even])
            least = min(least, size)
            if size < self.dim:
                out.append((chi, self._normal(even, chi)))
        return out, least

    def _normal(self, even, chi):
        # a vector orthogonal to the even roots: remove from an odd root its part among them
        odd = next(r for r in self.roots if (self.mask[r] & chi).bit_count() % 2)
        frame, left = [], tuple(map(F, odd))
        for r in even:
            v = tuple(map(F, r))
            for f in frame:
                v = add(v, times(-dot(v, f) / dot(f, f), f))
            if any(v):
                frame.append(v)
                if len(frame) == self.dim - 1:
                    break
        for f in frame:
            left = add(left, times(-dot(left, f) / dot(f, f), f))
        return times(1 / dot(left, odd), left)


# ------------------------------------------------------------ slides are real bends
def gap_product(lat, normal):
    """Squared height of a layer, in units where neighbours are 1 apart."""
    return 1 / dot(normal, normal) / lat.norm


def bend_is_exact(lat, chi, normal, gap):
    """Move whole layers so that the gaps alternate between gap and product/gap.  Does every
    sphere still pass through all its points, and do all spheres keep one common size?"""
    heights = {r: dot(r, normal) for r in lat.roots}
    if any(h not in ((1, -1) if (lat.mask[r] & chi).bit_count() % 2 else (0,)) for r, h in heights.items()):
        return False
    k = gap_product(lat, normal)
    z = {-1: -k / gap, 0: F(0), 1: F(gap), 2: gap + k / gap}
    sizes = set()
    for layer in (0, 1):
        centre = (z[layer - 1] + z[layer + 1]) / 2
        for h in heights.values():
            sideways = 1 - h * h * k
            sizes.add(sideways + (z[layer + int(h)] - centre) ** 2)
    return len(sizes) == 1


# ------------------------------------------------------------ direct count on a patch
def patch(lat, reach):
    """Centres within the given squared distance (in units of a neighbour), and the points that
    their spheres pin down, each with its parity mask and its list of centres."""
    zero = (0,) * len(lat.roots[0])
    masks = {zero: 0}
    masks.update(lat.mask)
    if reach > 1:
        for a, b in combinations(lat.roots, 2):
            s = add(a, b)
            if dot(s, s) <= reach * lat.norm:
                masks[s] = lat.mask[a] ^ lat.mask[b]
    centres, points = sorted(masks), {}
    for i, c in enumerate(centres):
        for r in lat.roots:
            p = add(c, r)
            points.setdefault(p, (masks[c] ^ lat.mask[r], []))[1].append(i)
    points = {p: v for p, v in points.items() if len(v[1]) > lat.dim and rank(
        [as_row(lat.dual(add(p, times(-1, centres[i])))) for i in v[1]]) == lat.dim}
    return centres, points


def motions_of_patch(lat, centres, points):
    """|p - c|^2 = r^2 differentiated, for every point on every sphere."""
    d, rows = lat.dim, []
    for i, c in enumerate(centres):
        for j, (p, (_, members)) in enumerate(points.items()):
            if i in members:
                row = {(d + 1) * i + k: -x for k, x in enumerate(lat.dual(p) + (1,))}
                row.update({(d + 1) * len(centres) + d * j + k: x
                            for k, x in enumerate(lat.dual(add(p, times(-1, c))))})
                rows.append(row)
    return (d + 1) * len(centres) + d * len(points) - rank(rows)


def known_motions(lat, slices):
    """The sphere-preserving maps and the slides, as functions of (point, parity mask)."""
    s, out = lat.simple, []
    out += [lambda v, m, a=a: a for a in s]
    out.append(lambda v, m: v)
    out += [lambda v, m, a=a, b=b: add(times(dot(a, v), b), times(-dot(b, v), a)) for a, b in combinations(s, 2)]
    out += [lambda v, m, a=a: add(times(2 * dot(a, v), v), times(-dot(v, v), a)) for a in s]
    sign = lambda m: -1 if m.bit_count() % 2 else 1
    out += [lambda v, m, chi=chi, u=u: times(sign(m & chi), u) for chi, u in slices]
    return out


def _mod(x):
    x = F(x)
    return x.numerator * pow(x.denominator, -1, PRIME) % PRIME


def keeps_spheres(lat, move, centre, mask):
    """Is root . move(centre + root) a linear function of the root plus a constant?"""
    plain = [as_row(r + (1,)) for r in lat.roots]
    full = [{**row, len(row): _mod(dot(r, move(add(centre, r), mask ^ lat.mask[r])))} for r, row in zip(lat.roots, plain)]
    return rank(full) == rank(plain)


def seen_on_patch(moves, points):
    """How many of the motions can be told apart on the points of the patch."""
    return rank([{k: _mod(x) for k, x in enumerate(c for p, (m, _) in points.items() for c in move(p, m))}
                 for move in moves])


# ------------------------------------------------------------ results
def study(name):
    lat = Lattice(name)
    n = lat.dim
    slices, least = lat.slices()
    out = {
        "dimension": n, "neighbours": len(lat.roots), "sphere_preserving": (n + 1) * (n + 2) // 2,
        "slides": len(slices),
        "gap_products": sorted({str(gap_product(lat, u)) for _, u in slices}),
    }
    checks = {
        "simple_roots": len(lat.simple) == n and len(lat.mask) == len(lat.roots),
        "squares_of_roots_span": rank([{(i, j): r[i] * r[j] for i in range(n) for j in range(i + 1)}
                                       for r in map(lat.dual, lat.roots)]) == n * (n + 1) // 2,
        "even_roots_miss_at_most_one_dimension": least >= n - 1,
        "every_slide_is_a_real_bend": all(bend_is_exact(lat, chi, u, gap) for chi, u in slices
                                          for gap in (F(1), F(3, 5))),
    }
    if name in PATCHES:
        centres, points = patch(lat, PATCHES[name])
        moves = known_motions(lat, slices)
        out["patch"] = {"spheres": len(centres), "points": len(points),
                        "motions": motions_of_patch(lat, centres, points),
                        "known_motions_told_apart": seen_on_patch(moves, points)}
        checks["patch_has_only_known_motions"] = (
            out["patch"]["motions"] == out["patch"]["known_motions_told_apart"]
            and all(keeps_spheres(lat, move, r, lat.mask[r]) for move in moves for r in lat.simple[:2]))
    return out, checks


def run():
    lattices, checks = {}, {}
    for name in NAMES:
        lattices[name], checks[name] = study(name)
    slides = {name: v["slides"] for name, v in lattices.items()}
    checks["overall"] = {
        "only_E8_has_no_slides": [n for n, v in slides.items() if v == 0] == ["E8"],
        "A_n_formula": all(slides[n] == 2 ** int(n[1]) - 1 for n in NAMES if n[0] == "A"),
        "D_n_formula": all(slides[n] == int(n[1]) + 2 ** (int(n[1]) - 1) for n in NAMES if n[0] == "D"),
        "E6_27_and_E7_28": (slides["E6"], slides["E7"]) == (27, 28),
    }
    return {
        "object_id": "LAB.FLOWER.DIMENSIONS",
        "version": "0.1",
        "standing": "RESEARCH_SNAPSHOT_NOT_A_RECEIPT",
        "claim_type": "MATH",
        "lattices": lattices,
        "checks": checks,
        "status": "PASS" if all(v for c in checks.values() for v in c.values()) else "FAIL",
        "does_not_establish": [
            "the theorem itself, which is proved by hand in docs/FLOWER_DIMENSIONS.md and is unreviewed",
            "rigidity for finite patches, which can have extra motions at their edge",
            "that mixtures of slides extend to finite bends",
            "novelty",
            "any theological or physical claim",
            "independent reproduction (R2)",
        ],
    }


def svg():
    ink, gold, red, parts = "#2f4858", "#d99a2b", "#b5452c", []
    tilt = 0.36

    def ball(cx, gap):
        other, unit, cy = (2 / 3) / gap, 118, 232
        z = {-1: -other, 0: 0.0, 1: gap}
        centre = (gap - other) / 2
        radius = sqrt(1 + centre ** 2)
        at = lambda x, y, h: (cx + unit * x, cy - unit * ((h - centre) * sqrt(1 - tilt ** 2) - y * tilt))
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{unit * radius:.2f}" fill="#eef3f6" stroke="{ink}" stroke-width="1.6"/>')
        ring = lambda r, start, count: [(r * cos(start + 2 * pi * k / count), r * sin(start + 2 * pi * k / count))
                                        for k in range(count)]
        for h, dots, colour in ((-1, ring(1 / sqrt(3), 0.2 + pi / 6, 3), red), (0, ring(1, 0.2, 6), ink),
                                (1, ring(1 / sqrt(3), 0.2 + pi / 2, 3), red)):
            flat = [at(x, y, z[h]) for x, y in dots]
            parts.append('<path d="M' + "L".join(f"{x:.2f} {y:.2f}" for x, y in flat)
                         + f'Z" fill="{colour}" fill-opacity="0.16" stroke="{colour}" stroke-width="1.2"/>')
            parts.extend(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" fill="{gold}" stroke="{ink}" stroke-width="0.8"/>'
                         for x, y in flat)

    ball(190, sqrt(2 / 3))
    ball(560, 1.12)
    from research.lab import icosahedron_e8 as ico
    flat = ico.coxeter_plane(ico.generate([ico.fifth_turn(v) for v in ico.icosahedron()[:3]]))
    top, phi = max(sqrt(x * x + y * y) for x, y in flat.values()), (1 + sqrt(5)) / 2
    for shrink, colour in ((1, ink), (1 / phi, red)):
        parts.extend(f'<circle cx="{930 + 140 * shrink * x / top:.1f}" cy="{232 - 140 * shrink * y / top:.1f}" '
                     f'r="2.6" fill="{colour}"/>' for x, y in flat.values())
    text = lambda x, y, s, n, c=ink: f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{n}" fill="{c}">{s}</text>'
    for x, title, note, more in (
            (190, "3D Flower", "One sphere and its 12 neighbours,", "in three equally spaced layers"),
            (560, "3D Flower, bent", "Unequal gaps, still one sphere:", "neighbouring gaps multiply to 2/3"),
            (930, "E8 Flower", "240 neighbours in 8 dimensions:", "no such layers, so no bend")):
        parts += [text(x, 40, title, 20), text(x, 408, note, 14), text(x, 428, more, 14)]
    return "\n".join((
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 480" width="1120" height="480" '
        'font-family="Georgia, serif">',
        "<title>Which Flowers bend?</title>", '<rect width="100%" height="100%" fill="#fbf8f1"/>', *parts,
        text(560, 464, "Float drawing, not evidence.", 12, "#8a8172"), "</svg>")) + "\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--write"]):
        print(__doc__)
        return 2
    doc = run()

    def save():
        RESULT.write_text(sy.dumps(doc), encoding="utf-8")
        RENDER.write_text(svg(), encoding="utf-8")
    return gate.finish(sy.dumps(doc), gate.not_pass(doc), save if argv else None)


if __name__ == "__main__":
    raise SystemExit(main())
