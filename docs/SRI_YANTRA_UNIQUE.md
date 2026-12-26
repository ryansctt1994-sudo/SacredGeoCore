# The one Sri Yantra that meets Kulaichev's extra conditions

**Read as below, the conditions have exactly one solution. It cannot be drawn with straightedge
and compass, and it misses the traditional 43-triangle pattern by a hair.**

Status: research snapshot, not a v0.1 receipt and not R2. The argument has not been reviewed by
a mathematician.

    python -m research.lab.sriyantra_unique
    python -m unittest tests.test_sriyantra_unique

![The unique diagram](../research/renders/sriyantra_unique.svg)

## The question

[Exact Sri Yantras](SRI_YANTRA.md) come in a family with four free choices. In 1984 A. P. Kulaichev
added four conditions, enough in principle to pin down a single diagram. A. Chiodo
([2021](https://doi.org/10.5802/crmath.163), section 1.2.4 and footnote 19) reports that Kulaichev
left uniqueness undecided, and lists it as still open.

The conditions, as used here:

- **(a)** the two large triangles, 3 and 7, are congruent;
- **(b)** the base corners of triangle 1 lie on the outer circle;
- **(c)** the base corners of triangle 9 lie on the outer circle;
- **(d)** the circle inscribed in the innermost triangle has the same centre as the outer circle.

**This is a reading, not a quotation.** Chiodo's footnote says that the *circumcircles* of triangles
1 and 9 coincide with the outer circle. Taken literally that is impossible: the tip of triangle 1 is
the midpoint of triangle 6's base, which is inside the circle, and likewise for triangle 9. Placing
the base corners on the circle is the natural repair. Kulaichev's own paper was not available.

## Results

1. **Exactly one diagram** obeys the 21 rules and (a) to (d), with the nine bases in the usual order.
2. **It cannot be constructed with straightedge and compass.** One of the numbers that describes it
   has degree 174 over the rationals, and 174 is not a power of 2. The general family, by
   contrast, is constructible (Chiodo's theorem).
3. **It does not have the 43-triangle pattern.** A corner of triangle 5 pokes out of triangle 4 by
   0.000354 of the diameter. The regions are 41 triangles and 4 quadrilaterals. The eye cannot
   see this, but it means no diagram satisfies the rules, (a) to (d) and the 43 pattern together.

The base depths, for a circle of diameter 1, are

    0.10327  0.26182  0.36027  0.41323  0.47148  0.55071  0.63973  0.74903  0.92006

with 40 places in `research/results/sriyantra_unique_v0.1.json`. The innermost triangle is not
equilateral: its base angles are about 55.8°.

## Reduction to two unknowns

Use the parabola coordinates and the numbers A, m, t, s, ρ of [the earlier note](SRI_YANTRA.md).
Condition (a) says ρ² = 1/A. Base 3 lies above base 7, so 0 < A < 1. Put q = A/t and μ = m/A,
and let Aw be the half width of triangle 8's side at base 3, with β = w/A².

- Condition (c) becomes A⁴μ² = (1−A²μ)(1−μ). Base 9 lies below base 7 only for the root with
  0 < μ < 1, and there is one such root.
- Condition (b) becomes A⁴β²(1+Aβq)² = (1−A²β)(1−β). The left side grows with β and the right
  side shrinks, so there is one root in (0,1), and it decreases in A and in q.
- The last contact rule (1,4,6) becomes, with k = 1−Aμ, Δ = q+Ak² and N = μ−β(q+Ak),

      E1 = (q+Aμ)(Δ+N) − (Δ−AqN)(1+A²μ+2Aq)β = 0.

- Condition (d) becomes

      E2 = (μ−β+qβ)·√((1−A)²+A⁵β²(1+q)²) − A^(5/2)·β(1−q)(μ+β+qβ) = 0.

  The shared centre lies inside the innermost triangle, so above its tip, which gives t > A and 0 < q < 1.

So μ and β are functions of A and q, and every solution is a point of the open unit square where
E1 = E2 = 0. The tests check each step exactly against the triangles at 60 random rational points.

## Proof that there is one solution

Everything uses interval arithmetic on integers, rounded outward. No floats are involved.

- **Corner.** For 0 < A, q ≤ 1/16, E1 is positive: E1/A = A·P + q·R, where P and R are each a positive
  constant plus terms shown to be smaller.
- **Everywhere else** outside a small box, the square is covered by 601 rectangles. On each one, E1
  or E2 is proved to have no zero.
- **In the box** 574/1024 ≤ A ≤ 579/1024, 476/1024 ≤ q ≤ 481/1024, the Krawczyk test succeeds: there
  is exactly one common zero.

The diagram's coordinates are then certified to 45 places, as are the order of the bases and the
overshoot of triangle 5.

## Proof that the degree is 174

Let z > 1 satisfy A²z² − (1−A²)z − A² = 0, so A² = z/(z²+z−1). Writing β = (y²−1)/(y²−A²) turns E1 = 0
and E2² = 0 into two polynomial equations in y, z and A.

- Eliminating y and then A gives an integer polynomial in z that equals, up to a constant,
  z¹⁵⁵(z−1)¹⁷²(z+1)¹⁹⁷(z²+z−1)¹⁷·f(z), where f has degree 174. This identity is proved by comparing both sides at
  more points than their degree, modulo a number larger than any possible difference in coefficients.
- Since z > 1, z is a root of f.
- f is irreducible modulo 419 (Rabin's test), and 419 does not divide its leading coefficient, so f is
  irreducible over the rationals and z has degree 174.

Points built with straightedge and compass have coordinates of degree a power of 2. If the diagram
were constructible, A² (a ratio of base depths in parabola coordinates) and hence A and z would be too.

As a separate check, f has 30 real roots. Computed numerically, only one of them comes from values
of A, q and β that are all between 0 and 1, and it is this solution. That check is not part of the repository.

## Limits

- Everything depends on the reading of (b) and (c) above, and on Chiodo's summary of (a) and (d).
- Some authors replace (a) with an equilateral triangle 1. That version is not studied.
- "43 triangles" was tested on this diagram and on several others, not characterised in general.
- Novelty is not claimed. Kulaichev (1984), Huet (2002), Rao (1998), Tahta (1992) and Pustynski (2014)
  were not read, nor was a website titled "Śrī Yantra — solved exactly". A search summary says Pustynski
  bounds the degree for Kulaichev's equations by 12544; that was not checked.
- This says nothing about which diagram is traditional, correct or sacred.
