# Can points that start the same grow different roles? Guesses, written before any code

This version of the page is committed before the program exists; the results will replace it. It follows
[Mercurius](MERCURIUS.md). No point is given a name or a job.

## The model

- **Shapes.** 37 points: the perfect Flower; the Flower with two random cuts; a random network with the Flower's degrees.
- **Experience.** A world has 8 kinds of event. Each is a random signal of 8 steps sent into the centre of one half. The waves
  of the last page (κ = 1/2, 0.95 kept per step, L divided by its mean degree) carry it. After the last step each point hears 4 numbers: the wave at its place in both
  halves. They are scaled so that a point's average loudness is 1, and noise of 0.2 is added to each number.
- **Memory.** Each point has 4 weights w, the same for all at the start. Its response is r = max(0, w·x). It learns by w ← w + 0.05·r·x, then
  w is scaled to length 1.
- **Competition** (in some arms). A point learns only when its response, less a handicap, is no lower than that of any linked neighbour. The
  handicap rises when it wins and falls when it loses, so that everybody wins about one time in six.
- **A life** is 2000 random events. The same world is lived three times, with other events and other noise. 20 worlds.
- **Arms.** Each shape with no learning; learning; learning with competition.

## What is measured

A point's *role* is its response to the 8 events without noise, less its mean.

- **Lasting**: correlation of a point's role at half-life with its role at the end.
- **Fated**: correlation of a point's role between two lives in the same world. High means place and world decide the role, not the life.
- **Individuality** = lasting − fated. High only for roles that last *and* could have been otherwise.
- **Telling events apart**: share of 400 new noisy events named correctly from the 37 responses, by the nearest noise-free pattern.
- **Regrowth**: at the end, 9 random points are reset to the start and life goes on for 1000 events. Do they return to their old role more than
  to the role the same place has in another life?

## By hand

With no noise in a perfect Flower, points that are copies of each other hear the same, learn the same and compete the same. So however rich the
experience, there are never more than 6 roles among 37 points. Learning alone cannot break symmetry.

## Guesses

A guess holds if its direction is seen in at least 16 of 20 worlds (chance of that by luck: 0.6% per comparison).

1. With competition, changing one weight of one point by 10⁻¹² is enough to break the symmetry above.
2. Learning without competition gives no individuality: below 0.1 on average in every shape.
3. Competition gives more individuality than learning alone, in every shape.
4. **Flaws make roles more fated, not more individual**: with competition, the perfect Flower has more individuality than the Flower with two cuts.
5. The others hold a place open: with competition, reset points in the perfect Flower return to their old role more than to another life's role.
6. Competition is useful: events are told apart better than with learning alone, in every shape. I am least sure of this one.

Worlds 101–103 may be used to find mistakes in the program. Any change to the numbers above will be listed. The comparison is run on worlds 1–20.

**Changed after worlds 101–103, before worlds 1–20 were run.** (a) Events are told apart at noise 1.0, not 0.2, where nearly every answer was right.
(b) A point that answers no event at all has no role to correlate. Two such silent roles now count as the same, and a silent one and another as
unrelated. (c) Not stated above: the handicap moves by 0.02 × (won − 1/6) per event, and in guess 1 a point of each of the 6 kinds is nudged in turn.

## What would count against it

If roles without competition are just as individual, or if roles do not last, or if they are no use for telling events apart.
