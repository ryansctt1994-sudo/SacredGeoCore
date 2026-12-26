# Four guesses about sacred geometry

An exploratory notebook. The assistant working on this repository wrote down four guesses, then tested
them. Two held up and two were half right. The opinions at the end are opinions.

Status: research snapshot, not a v0.1 receipt and not R2. Novelty is not claimed.

    python -m research.lab.explorations
    python -m unittest tests.test_explorations

## 1. "An exactly golden Sri Yantra exists." Yes.

![A golden Sri Yantra](../research/renders/golden_sriyantra.svg)

It is often said that the Sri Yantra's large triangles have the Great Pyramid's angle, near 51.8°. The
"golden" version of that angle has slope √φ. For a triangle in a circle with its tip on the circle and its
base at depth b (diameter 1), slope² = b/(1−b). That equals φ only when b = 1/φ. So:

**A large triangle has the golden angle exactly when its base cuts the diameter in the golden ratio.**

Asking this of both large triangles forces A = 1/φ in the notation of [Exact Sri Yantras](SRI_YANTRA.md). The
diagram above obeys all 21 rules and has 43 small triangles, and every depth has the form a + b√5 with
fractions a and b. It is squatter than traditional drawings.

It shows that the golden angle is *possible*. It is not forced: in a scratch sample of 3,000
random diagrams, the angle ran from about 45° to 62°. It says nothing about what any tradition intended.

## 2. "The golden ratio is not special in the Flower of Life." Yes.

Join any two of the 37 lattice points of the Flower by a straight line and see where it crosses the 19
circles. The square roots needed are those of

    2, 3, 7, 10, 13, 19, 21, 57, 73, 97

and **√5 is not among them**, so the golden ratio is not there either. Lines through lattice points need √5
only if two points on them are at least √57 ≈ 7.5 radii apart, and the points of the Flower are at most 6 apart.

The golden ratio does appear once lines are drawn through *crossings* of lines. The classic case is
Odom's: extend the segment joining two side midpoints of an equilateral triangle to its circumcircle.
By then many other roots appear too. In one trial with 6,023 such lines, √5 ranked 65th of 752.
That ranking depends on which lines are drawn, and the trial is not in the repository.

## 3. "Near-misses are cheap." Half right.

The guess was that almost any Sri Yantra contains φ or π to within 0.1%. Among 600 random valid diagrams,
taking all ratios between 37 natural lengths:

| within 0.1% of | share of diagrams |
|---|---|
| φ | 59% |
| π | 35% |
| at least one of nine famous numbers | 99.8% |
| a dull number such as 1.61371 | 55% to 65% |

So one particular number is a coin toss, but *some* famous number is nearly certain, and φ does no
better than numbers nobody cares about. Finding φ to three digits in a diagram is not evidence of anything.

A live example: in the [unique diagram](SRI_YANTRA_UNIQUE.md), base 7 is at depth 0.63973. At 0.64
the large triangle would be built from 3-4-5 triangles. It is tempting, it is off by 0.03%, and it is
certainly not exact.

## 4. "The Flower is full of free coincidences and rigid; the Sri Yantra has none." Wrong about rigid.

Let every circle change size and place, and let every point where three or more circles meet move, but
undo no meeting. Count the ways to move (to first order), and count the meetings that follow from the others.

| | circles | ways to move | meetings that come free |
|---|---|---|---|
| Flower, 2 rings | 19 | 12 | 1 |
| 3 rings | 37 | 12 | 7 |
| 4 rings | 61 | 12 | 19 |
| 5 rings | 91 | 12 | 37 |
| Sri Yantra | | 4 | 0 |

**The Sri Yantra gets nothing free.** Its 23 conditions are independent. Each one has to be earned.

**The Flower's free meetings are 1, 7, 19, 37, ...: the Flower's own circle counts, two rings back.**

**The Flower is not rigid.** Six of the 12 motions are the usual ones that turn circles into circles. The other
six are extra. With z the position of a point, they are:

- three in which alternate rows slide sideways in opposite directions, one for each direction of rows;
- z³ − z̄, i(z³ + z̄) and i(z⁴ + 2z̄²).

### Proof that there are exactly 12 for any number of rings from 2 up

*At least 12.* Each listed motion keeps the six neighbours of every point on a circle, to first order. This is a
polynomial identity of degree at most 4 (or repeats after two steps) and is checked exactly on a 7 by 7 box. The
12 are independent already on the 19 points of the 2-ring Flower.

*At most 12.* For 2 rings, an exact rank computation gives 12. Now add ring n+1 with n ≥ 2, and suppose
nothing moves in the first n rings. A new point that is not a corner lies on two circles of ring n, which
cross there, so it stays. Each new circle that is not at a corner then has at least three fixed points, so it
stays. A new corner point lies on fixed circles, so it stays, and then so does the corner circle. Hence a motion is
determined by what it does to the first n rings, and the count cannot grow. ∎

Counting meetings then gives 3n² − 9n + 7 free ones, which is the number of circles in a Flower of n − 2 rings.

### A real bend, not just a first-order one

![The Flower bending](../research/renders/bending_flower.svg)

Put the points of row a at height ah ± u, with the sign alternating from row to row, and the circle centres at ah ∓ u.
Every circle passes through its six points exactly when h² = 3/4 + 4u², and all circles have radius² = 1 + 4u².

- The perfect Flower cannot be drawn with all its points on a square grid, because no equilateral triangle can.
  Bent Flowers can: 2h + 4u = k gives h = (k + 3/k)/4 and u = (k − 3/k)/8 for any fraction k.
- At k = 3 the rows are as far apart as the points, and the radius is √5/2 = φ − ½. So √5 arrives when
  the Flower leaves its √3 world. By the lesson of guess 3 this is a curiosity: a family
  that bends smoothly passes through every nearby number.

In floating point, random mixtures of all 12 motions also continued to real bends of 19, 37 and 61 circles.
That check is not in the repository, and no general proof is given.

Flexible hexagonal circle patterns are a known subject; see
[Bobenko, Hoffmann and Suris](https://arxiv.org/abs/math/0104244). Only its abstract was consulted, so
some or all of this may be there already.

## Opinions

- **The heart of the subject is meeting, not measuring.** What sets these figures apart is that many things
  meet that did not have to. That can be counted. Ratios to three digits cannot carry the same weight.
- **The Flower and the Sri Yantra are opposites.** In the Flower, symmetry hands you meetings for free. In the Sri
  Yantra every meeting costs one unit of freedom and nothing is handed out. That may be why anyone
  with a compass can draw the first and almost nobody can draw the second accurately.
- **A claim is interesting when it is exact and forced.** "The golden angle and the golden cut are the same
  condition" passes. "This length is about φ" does not.

## Next guesses

1. All 12 motions of the Flower extend to real bends, for any number of rings.
2. The Flower made of spheres in three dimensions is much stiffer, because space has far fewer
   angle-preserving maps than the plane. *Tested since: partly wrong, and more interesting. See
   [The Flower in higher dimensions](FLOWER_DIMENSIONS.md).*
