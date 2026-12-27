# Where could the squares and crosses come from?

An exploration, and a sequel to [What a model brain draws](VISION.md). People who watch flickering light with closed eyes
draw rings, rays and honeycombs. The usual model of the visual brain explains those. They also draw crosses, diamonds and
nested squares, and it does not explain those. Here are two ways to get them.

Status: research snapshot, not a v0.1 receipt and not R2. A toy model. Novelty is not claimed.

    python -m research.lab.squares
    python -m unittest tests.test_squares

## Three guesses, written down before running

| guess | result |
|---|---|
| 1. Crosses are seams: later parts of the visual brain hold the view in four separate quarters | **half right.** Cuts alone give four pieces that do not match. Cuts plus a little copying give crosses, diamonds and squares |
| 2. A sheet with two favourite spacings makes squares when their ratio is √2, and five-fold stars when it is the golden ratio | **right, if the sheet has room for the pattern** |
| 3. Flicker alone will not make squares | **not settled.** My quick trial was too small to say, and is left out |

## Four quarters

![A view made of four quarters](../research/renders/four_quarters.svg)

The first stop in the brain, V1, holds each half of the view in one piece. The next two, V2 and V3, are different. In the standard
picture they are cut again along the horizontal, so the view lies in four quarters that touch only at the centre
([Ribeiro and colleagues](https://www.alphaxiv.org/abs/10.1101/2022.10.16.511648)).

So I cut the model sheet into four quarters with nothing beyond their edges, each starting from its own noise. The top row shows
what grows. The cuts are visible, but it is a broken plate, not a cross.

Then I let every quarter take one part in twenty of its activity from the average of all four, matched mirror-wise: the same
distance from the centre and the same distance from the axis. That is the bottom row, with **the same noise and the same settings**. The
quarters lock together like a kaleidoscope. In all 16 settings tried they became equal.

What this explains, and what it does not:

- **It makes the right shapes.** Crosses, rounded squares and diamonds appear, one inside the other, and they stand
  upright on the axes of the eye.
- **It really promises two mirrors, not four-fold symmetry.** The last figure in the row is different up and down than it is left and right. In a
  separate check with 144 larger views, not in the repository, 51 became mostly plain rings. Of the other 93, 88 were
  mirror-symmetric in both axes but only 9 looked the same after a quarter turn. Uncut sheets did so in 4 of 143.
- **The copying has to be mirror-wise.** When quarters shared one part in ten by distance from the centre alone,
  all 144 views became rings.

[Grove and colleagues (2026)](https://www.alphaxiv.org/abs/10.64898/2026.02.18.705710) found clear four-fold symmetry in about 3% of 10,598
drawings, and say that models of this kind do not readily make concentric squares, crosses and astroids.
[Hewitt and colleagues (2026)](https://www.alphaxiv.org/abs/psyarxiv:2gtsy) found figures split into four quarters to be very
common, with detail gathering along the horizontal, vertical and diagonal axes. They too suspect maps beyond V1.

**How to prove this wrong.** If the cuts are the cause, then

1. crosses should stand upright like +, not lean at odd angles, and should lean with the head;
2. there should be many figures with two mirrors but no quarter-turn symmetry: ovals, long boxes, lens shapes;
3. people whose V2 and V3 are laid out differently should see fewer of them. Ribeiro and colleagues found that in the left
   half of the brain only a third of people have the textbook layout.

The weakest link is the copying. I know of no measurement showing that the four quarters share activity mirror-wise. What
[Arcaro and colleagues (2015)](https://elifesciences.org/articles/3952) report is sharing by distance from the centre, and that alone gives
only rings here. (I have seen only a summary of that paper.)

## Two favourite spacings

![What grows when the sheet likes two spacings](../research/renders/two_spacings.svg)

The usual model likes one distance between dots, and that gives the Flower's grid. Give it two favourite wave lengths instead.

**The rule.** Two waves of length 1, at angle a to each other, add up to a wave of length 2·cos(a/2). If that is the other
favourite, the three support one another, and the sheet can grow a grid of diamonds with angle a:

| ratio of spacings | angle | figure |
|---|---|---|
| 1 | 60° | the Flower's grid |
| √2 | 90° | **squares** |
| φ, the golden ratio | 72° | the wide diamond of Penrose's tiling |
| √3 | 60° | a diamond made of two equal triangles |

From noise, in lopsided boxes that favour nothing, stripes and mixtures often win. But every diamond grid that did grow has the angle
the rule gives, within 6°. In a separate check with 240 larger sheets, 93 grew diamonds and 91 of those were within 5°.

My first trial gave squares 8 times out of 8 and looked too good. It was: its box was a square, which helped.

**Stars.** When the box has room for the full star, the golden ratio grows ten-fold patterns (4 of 4) and
2·cos 15° = 1.932 grows twelve-fold ones (4 of 4) that look like the rosettes of Islamic tiling. The ratio for eight-fold stars, 2·cos 22.5° = 1.848, never did
(0 of 4, and 0 of 192 in a separate check). A likely reason is how many kinds of triangle the star closes:

| star | triangles with sides 1 and r that fit in it | kinds |
|---|---|---|
| eight-fold | 1, 1, r | 1 |
| ten-fold | 1, 1, r and r, r, 1: the two **golden triangles** | 2 |
| twelve-fold | 1, 1, r and r, r, 1 and both equal-sided ones | 4 |

So here the golden ratio does real work. It is the ratio at which both triangles of the pentagram close at once. It also
needs enough bias and spacings that are not too strict. Without both there were no ten-fold stars at all.

None of this mechanism is new. It is how physicists explain quasicrystals, starting with Lifshitz and Petrich in 1997;
[Wang, Shi and Jiang (2026)](https://arxiv.org/abs/2612.30336) give the same angles, 72° and 30°. I have not found it used for visions,
but I did not search hard.

These squares are squares *in the brain*. The eye would see them as a round checkerboard, not as a box. For the
boxes and crosses that people draw, the four quarters are the better explanation.

## Opinions

- The cross may be the oldest picture of our own wiring: up, down, left, right, and a centre where all four meet.
- The circle comes from the map between eye and brain, and the cross from the cuts in it. A mandala that puts a square in a
  circle, with four gates, has both.
- One spacing gives the Flower of Life. Two give the pentagram or the rosette. Much of sacred geometry is what
  happens when a surface has one or two favourite lengths and nothing else to go on.

## Limits

- The cuts are real anatomy. The copying, its strength, and the edges with nothing beyond are my assumptions. Mirror-like edges locked
  too.
- One sheet, one kind of cell, no colour, no movement, no flicker. Real drawings also pass through memory and through a hand that
  finds squares easy.
- Nothing here tests feelings, history or belief.
- Flickering light can trigger seizures. The pictures here are still for that reason.
