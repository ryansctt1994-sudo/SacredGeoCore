# From the icosahedron to E8

**The 240 roots of E8 are two copies of the icosahedron's symmetries, one φ times smaller than the other.**

Status: research snapshot. The mathematics is known; what is new here is an exact,
rerunnable check that starts from this repository's own objects. Not a v0.1 receipt and not R2.

    python -m research.lab.icosahedron_e8
    python -m unittest tests.test_icosahedron_e8

![The 240 roots of E8](../research/renders/icosahedron_e8.svg)

## The steps

1. **Start with the icosahedron** in `SGC.PLATONIC`, with vertices (0, ±1, ±φ) and cyclic shifts.
2. **Turn its rotations into quaternions.** A 72° turn about a vertex v is the quaternion
   (φ + v/φ)/2. Three of these generate exactly 120 unit quaternions, which give each of the
   60 rotations twice, as q and −q.
3. **See the 600-cell.** These 120 points are the vertices of a regular four-dimensional solid
   with 720 edges. Each point has 12 nearest neighbours. The neighbours of 1, scaled, are
   exactly the icosahedron we started from.
4. **Add a golden copy.** Take the 120 quaternions and the same 120 divided by φ.
5. **Measure with a rational length.** Squared lengths here have the form x + y√5. Use 2(x + y)
   instead. This is still positive definite, and now all 240 vectors have the same norm, 2.

The 240 vectors are closed under their own reflections, have rank 8, and give a connected
Cartan matrix with branches 1, 2 and 4 and determinant 1. That identifies E8.

## One construction, three sizes

The same golden doubling works on smaller pieces of the same 120 quaternions:

| start | elements | with golden copy | root system |
|---|---|---|---|
| pentagon rotations (`SGC.PENTAGRAM.PHI`) | 10 | 20 | A4 |
| icosahedron's 15 mirrors, both normals of each | 30 | 60 | D6 |
| all 120 rotation quaternions | 120 | 240 | E8 |

## Further checks

- **Lattice.** The lattice the roots span is even with determinant 1. An exhaustive count finds
  240 vectors of norm 2, so there are no others, and 2160 of norm 4, the known E8 values.
- **30-fold symmetry.** The Coxeter element of the four-dimensional symmetry H4 acts on the
  E8 lattice with order 30 and characteristic polynomial x⁸+x⁷−x⁵−x⁴−x³+x+1, which is that of
  an E8 Coxeter element. This is why the picture has rings of 30.
- **Octonions.** Using the kernel's octonion table, the obvious 240 half-integer units are
  *not* closed under multiplication (known as Kirmse's mistake). Swapping index 0 with any one of the
  other seven makes them closed. A computed length-preserving map carries the icosahedral
  240 onto such a set of 240 octonions.

## Connection to Metatron's Cube

[The Metatron's Cube result](METATRON_CUBE.md) shows the icosahedron cannot fit in that
figure because the figure has no √5. Here √5 does the work: a second copy scaled by φ is
exactly what turns the icosahedron's symmetries into E8.

## Limits

- Only the root system and lattice are built, not the Lie group or Lie algebra E8.
- The octonion match preserves lengths and angles, not multiplication. Quaternions are
  associative and octonions are not, so no such map could preserve both.
- E8 also appears in theoretical physics. Nothing here supports a physical claim.

## Sources

- P.-P. Dechant, *The birth of E8 out of the spinors of the icosahedron*, Proc. R. Soc. A 472
  (2016), [arXiv:1602.05985](https://arxiv.org/abs/1602.05985). It builds E8 from the icosahedron by a
  related but different route, using Clifford algebra.
- J. H. Conway and N. J. A. Sloane, *Sphere Packings, Lattices and Groups*, for the icosians and
  the x + y norm. Cited from memory; edition and page not checked.
- J. C. Baez, *The Octonions*, Bull. AMS 39 (2002), for integral octonions. Cited from
  memory for this point; section not checked.
