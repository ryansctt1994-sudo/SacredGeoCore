# Exact Sri Yantras in whole numbers

**The nine triangles of the Sri Yantra can meet perfectly with every coordinate a whole number.**

Status: research snapshot, not a v0.1 receipt and not R2.

    python -m research.lab.sriyantra
    python -m unittest tests.test_sriyantra

![An exact Sri Yantra](../research/renders/sriyantra_exact.svg)

## The rules

They come from Alessandro Chiodo, [*On the construction of the Śrī Yantra*](https://doi.org/10.5802/crmath.163)
(2021). Triangles are numbered 1 to 9 by the height of their base, from the top. There are 21 rules:

- 2: triangles 3 and 7 are inscribed in the outer circle;
- 7: the tip of one triangle is the midpoint of another's base;
- 12: a side, a base and another side pass through one point.

Chiodo proved that all diagrams obeying these rules can be drawn with straightedge and
compass, and that they form a family with four free choices. The question here is narrower:
can every coordinate be rational?

## Result

Yes. Three examples are stored in `research/results/sriyantra_v0.1.json`:

| example | circle diameter | note |
|---|---|---|
| `small_numbers` | 389026879082805600 | 18 digits |
| `closest_to_traditional` | 31 digits | drawn above |
| `matching_large_triangles` | 42 digits | triangles 3 and 7 are congruent |

Each obeys all 21 rules exactly. Each also cuts into exactly **43 small triangles**, the
traditional number, counted with exact arithmetic.

The count matters. Some diagrams obey all 21 rules but have the wrong pattern. One with 41
triangles and four quadrilaterals is kept in the tests as a counterexample.

## One hidden symmetry

Let x be the depth below the top of a circle of diameter 1, and y the distance from the axis.
The perspective map x/(1−x) → k²·x/(1−x) sends the circle to itself, the axis to itself,
lines to lines and horizontal lines to horizontal lines. The rules use nothing else.

**So every Sri Yantra belongs to a one-parameter family of perspective copies**, and the four
free choices are really three choices of shape and one of viewpoint. Two consequences:

- one rational example gives infinitely many, one for each positive rational k;
- every shape has exactly one viewpoint in which triangles 3 and 7 are congruent.

## One equation

Put X = x/(1−x) and Y = y/(1−x). The circle becomes the parabola Y² = X. Use the symmetry to
put the corner of triangle 7 at (1, 1), and describe the rest by four numbers:

- the corner of triangle 3 is (A², A);
- the side of triangle 2 passes through (1, Am);
- the bases of triangles 6 and 4 are at X = A² + (1−A²)t/(1+t) and X = A² + (1−A²)s/(1+s).

Every rule but one then holds by construction. The last, for triangles 1, 4 and 6, holds exactly when

    t(A+mt)(s+A²)(1+(1−m)t) = (t−s)(t(1+Am)+2A²)(mt−s−ts(1−m)²)

The gap between the two sides of that last rule is −A·E / (t(A²+t)(1+s)(1+(1−m)t)), where E is
left minus right. The other factors are positive, so the gap is zero only when E is. This identity was
derived with a computer algebra system and is tested here at 150 random rational points.

The equation is quadratic in s. A shape is therefore rational when A, m and t are rational and
one discriminant is a perfect square. The last number, ρ, is the free choice of viewpoint, and is
also rational. Triangles 3 and 7 are congruent when ρ² = 1/A.

A computer search over A from 0.35 to 0.8, m from 0.2 to 0.8 and t from 0.6 to 5, with
numerators and denominators up to 56, found 30 well-formed shapes, 18 of them with 43
triangles. The search program is not part of the repository. The examples need no trust in
it: they are checked directly.

## Limits

- This does not single out one true Sri Yantra. There are infinitely many, even with whole numbers.
- Kulaichev's further conditions (such as centring the innermost triangle on the circle) are not
  studied, apart from congruent triangles 3 and 7. Chiodo lists uniqueness under them as open.
- Nothing here shows how historical diagrams were made. The numbers come from a modern search.
- Novelty is not claimed. A brief search found no earlier rational example, equation of this
  form or mention of the perspective symmetry, but Huet (2002), Kulaichev (1984), Tahta (1992)
  and Pustynski (2014) were not read, and five pages of Chiodo's paper (PDF pages 4, 9, 18, 19 and 21) were not seen.
