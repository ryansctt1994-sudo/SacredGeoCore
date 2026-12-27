# What a model brain draws when it sees nothing

An exploration. Many people see geometric patterns when their eyes get no picture: in flickering light, in migraine, on
psychedelics. The usual explanation is that the visual part of the brain makes them up by itself. So: does a brain
left alone draw the Flower of Life?

Status: research snapshot, not a v0.1 receipt and not R2. A toy model. Novelty is not claimed.

    python -m research.lab.vision
    python -m unittest tests.test_vision

## The model

This is the textbook idea of Ermentrout and Cowan (1979), as summarised by
[Tamekue, Prandi and Chitour](https://arxiv.org/abs/2207.03901). A sheet of cells excites near neighbours and calms far ones.
It starts from noise. What grows is then seen through the map from eye to brain, which away from the centre of gaze is
close to a complex logarithm: rings and rays in the eye become straight lines in the brain.

There are two dials. *Drive* is how excitable the sheet is. *Bias* is how unequally cells treat more and less activity.

## Three guesses, written down before running

![What grew](../research/renders/vision.svg)

| guess | in the model | in real people |
|---|---|---|
| 1. The Flower's six-fold grid appears by itself, not squares | yes, with some bias and gentle drive | six-fold grids yes, but **squares too** |
| 2. It is seen swelling outward, not flat | yes, because of the map | partly: flat grids are drawn too |
| 3. Sri Yantra, Metatron's Cube and five-pointed stars do not appear | nothing like them grew | not tested, but some drew nested triangles |

**In the model.** With no bias the sheet makes stripes, seen as rays, rings or spirals. With bias of 0.5 or more and gentle
drive, all 12 sheets grew dots in the Flower's grid (six-foldness 0.57 to 0.99; random dots give 0.37). Opposite
bias gives holes instead: a honeycomb. With strong drive the dots freeze in a jumble. In a separate check with
156 sheets and five kinds of wiring, not in the repository, no square grid ever grew.

**In people.** [Grove and colleagues (2026)](https://www.alphaxiv.org/abs/10.64898/2026.02.18.705710) sorted 10,598 drawings made after
sessions, most of them with flickering light. It is a preprint. Among its groups:

| drawings | share |
|---|---|
| radial lines and repeating round patterns | 14.2% |
| concentric circles, spirals | 8.5% |
| lattices, checkerboards | 7.2% |
| circles | 4.2% |
| spirals | 2.8% |
| hexagonal lattices | 1.6% |
| not sorted into any group | 41% |

They also found crosses, concentric squares and concentric triangles, and one of their example shapes is the **vesica
piscis**, the two-circle seed of the Flower. They point out that models like this one do not explain the flat grids or the
four-fold shapes. A square may also simply be easier to draw than a hexagon.

So the idea that the Flower is sacred because brains are built to draw it comes out weaker than hoped. What both the model and
the drawings favour is the **mandala**: rays, rings and spirals around a centre.

## The swelling Flower is exact

![Swelling Flowers](../research/renders/swelling_flower.svg)

The model suggested a Flower that grows outward. There is an exact one. Take the points AᵐBⁿ, for two complex numbers
A and B. Give each point z the circle with centre cz and radius |z|√(c²−1), where c > 1 is a real number.

**Claim.** Every circle passes through the six neighbours of its point exactly when A, B and B/A all satisfy
cosh(log|w|) = c·cos(arg w).

*Proof.* By scaling, take z = 1. A point w is on the circle when |w−c|² = c²−1, that is |w|² + 1 = 2c·Re w. Divide by 2|w|.
The condition does not change when w becomes 1/w, so it holds for all six neighbours A, B, B/A and their inverses. ∎

As in the flat Flower, six circles pass through every point, in three pairs that touch there. (Seen from the point 1, the
circles of w and 1/w have their centres at cw − 1 and c/w − 1. The condition makes the ratio of these a negative real
number, so the centres lie in opposite directions.) With N petals in each ring, c = 1/cos(2π/N), and each ring is larger than the last by e^ρ with

    cosh ρ = cos(π/N) / cos(2π/N)

- **Five petals is the smallest ring, and there cosh ρ = φ².** The golden ratio is never a ratio of distances between the flat
  Flower's points, but the five-petal one is built on it.
- **Six petals grow by √2 + √3 = 3.146 per ring**, within 0.2% of π. That is a coincidence, and a famous one.
- Spirals work too, such as the sunflower-like 5, 8 and 13 in the picture.
- If the brain's dots formed perfect triangles, the eye would see almost this figure: with 24 petals the growth per ring
  is 1.254 instead of 1.258.

**It answers an old question here.** In [Four guesses](EXPLORATIONS.md) the flat Flower had three motions that exist only in the
plane, found as formulas: z³ − z̄, i(z³ + z̄) and i(z⁴ + 2z̄²). A barely swollen Flower, after undoing ordinary
circle-preserving maps, moves by a multiple of **z³ − z̄**. This was worked out by series and checked numerically: a flower
10 times less swollen misses it by 100 times less. Spiral swelling should give the second motion. What the third one does is open.

Circles like these are known. [Bobenko and Hoffmann (2001)](https://arxiv.org/abs/math/0109018) study "Doyle patterns", in which three
circles meet at each point. Three such patterns, one per colour, should make up a swelling Flower. Their
[conformally symmetric family](https://arxiv.org/abs/math/0005245) has three parameters, the same as the number of plane-only motions
here. My guess is that this is no accident and that the third motion is theirs too.

## Opinions

- The Flower of Life and the mandala may be one figure: the same grid, flat on paper and swelling in the eye.
- "Sacred" patterns that are centred and grow outward feel like *looking*, because that is the shape of looking.
- The fours are the best clue. A model that explains why people see crosses and squares would teach more than one more
  model that makes hexagons. Two tries at one are in [Squares and crosses](SQUARES.md).

## Limits

- One sheet, one kind of cell, no colour or movement, and a map that is wrong near the centre of gaze, where the real one is
  nearly undistorted. How many petals a real brain would draw was not estimated.
- Nothing here tests feelings, history or belief.
- Flickering light can trigger seizures. The pictures here are still for that reason.
