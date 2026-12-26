# Are all five Platonic solids in Metatron's Cube?

**Answer: three are, exactly. The icosahedron and dodecahedron are not, in any projection.**

Status: research snapshot, internally checked. Not a v0.1 receipt and not R2.

    python -m research.lab.metatron_cube
    python -m unittest tests.test_metatron_cube

![Metatron's Cube and the five solids](../research/renders/metatron_platonic.svg)

## The question

Metatron's Cube is 13 points (a centre and two hexagons, the outer one twice the size of
the inner), with all 78 connecting segments drawn. It is often said to contain all five
Platonic solids. [MathWorld](https://mathworld.wolfram.com/MetatronsCube.html) says such claims
depend on the segments and projections chosen, and a
[Wolfram Demonstration](https://demonstrations.wolfram.com/MetatronsCubeAndThePlatonicSolids/)
notes that the icosahedron and dodecahedron need some off-centre points.

Here "contains a solid" means that some projection sends every vertex to one of the 13
points. Every edge is then drawn automatically, because all pairs are joined.

## From the Flower of Life

Take 19 unit circles centred on the triangular lattice.

- All 31 points where circles meet are lattice points themselves.
- 42 pairs of circles form a vesica (`SGC.VESICA`), and 27 pairs are tangent.
- The 13 points of Metatron's Cube are 13 of the 19 centres. The other six lie at distance √3.

## What fits

Every way of placing the vertices on the 13 points was checked, for orthographic views at
any scale and orientation:

| solid | exact views | up to symmetry | note |
|---|---|---|---|
| tetrahedron | 10 | 3 | two are a triangle and its centre; the third is oblique |
| cube | 2 | 2 | always a hexagon, with two opposite corners both at the centre |
| octahedron | 2 | 2 | the inner hexagon and the outer hexagon |

So the cube never appears with eight separate corners. The oblique tetrahedron has vertices
(−2,0), (−1,0), (−1,1), (0,−1) in lattice coordinates.

The test for an orthographic view is Gauss's: complex numbers z₁, z₂, z₃ are the images of
three equal perpendicular axes exactly when z₁² + z₂² + z₃² = 0 and they are not all zero.
The tests repeat the tetrahedron and cube searches with a separately written criterion.

## What cannot fit

**Theorem.** No projection of a regular icosahedron or dodecahedron, parallel or
perspective, from any position, sends all its vertices to points with rational lattice coordinates.

That covers the 13 points, all 313 points where the figure's lines cross, and every point
reachable from them by drawing more straight lines, since crossings of rational lines are rational.

*Proof.*

1. Both solids contain 12 regular pentagons: the neighbours of each icosahedron vertex, or
   the faces of the dodecahedron. Their planes come in distinct parallel pairs, and their
   normals span space.
2. So any centre of projection misses at least one of these planes. A finite centre cannot
   lie on both planes of a parallel pair. For a parallel projection, no direction lies in all
   the planes, because the normals span space.
3. For a plane that is missed, projection is an invertible projective map. It preserves the
   cross-ratio of the four rays from one pentagon vertex to the other four.
4. If the five images had rational coordinates, that cross-ratio would be rational. For a
   regular pentagon it is irrational: it lies in Q(√5) but not in Q. ∎

The program verifies steps 1 and 4 exactly for all 24 pentagons. Steps 2 and 3 are the
written argument above; they are not machine-checked.

The argument is elementary and may well be known. A brief web search did not find it published.

## Why it looks as if they fit

Seen down a 3-fold axis, an icosahedron is two concentric hexagons pointing the same way,
which is just how Metatron's Cube looks. But the icosahedron's outer hexagon is φ ≈ 1.618
times the inner one, and in Metatron's Cube it is exactly 2 times. In the picture above, the
icosahedron's inner hexagon is about 24% too big to land on the points.

Including the circles does not immediately help. Where the 39 lines meet the 13 circles of
radius ½, or the 19 flower circles, coordinates need at most √3 or √7, never √5.

## Limits

- With further compass work √5 can be constructed, and so can these solids. The theorem is
  about the figure and straightedge extensions of it, not every construction starting from it.
- Approximate drawings of all five solids are possible. They are not exact.
- Nothing here addresses the age, origin or meaning of either figure.
