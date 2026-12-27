# The E8 result in plain words

The exact version is in [the note](note/e8_note.pdf) and [the full page](E8_RIGID.md). No mathematician has checked it yet.

## In one breath

Draw a sphere around every point of a very regular pattern, through its nearest neighbours. Now try to move the points so that every sphere
still passes through all its points. In most of the patterns of this family you can: whole layers slide closer and further apart. In the
eight-dimensional pattern E8 you cannot, because it has no such layers.

## The flat version

The Flower of Life is this pattern in the plane: circles centred on a triangular grid, each through six neighbours.

![Which Flowers bend?](../research/renders/flower_dimensions.svg)

The grid is made of straight rows. Every neighbour of a point is in the same row or the row next door. So you can make the gaps between rows
narrow, wide, narrow, wide. If a narrow gap times a wide gap keeps the right value, every circle still passes through its six points.
The Flower has bent, and nothing broke.

The same trick works in three dimensions. A pile of oranges is made of flat layers, and every orange touches only its own layer and the next one up and down.

## Why E8 is different

Call a way of cutting a pattern into numbered flat layers **good** if every neighbour is in the same layer or the next one. Good cuts are what
make bending possible. The proof shows two things:

1. **From three dimensions up, good cuts are the only way to start bending.** Apart from motions that turn every sphere into a sphere anyway (moving, turning, resizing and
   inverting the whole picture), every motion is a mix of these layer slides.
2. **E8 has no good cut.** However you cut E8 into numbered layers, some neighbour jumps two layers or more.

A picture for the second point: such a neighbour is like a bolt through three sheets. The sheets can no longer slide against each other.

Why does E8 always have a bolt? In any of these patterns, each point of the pattern gives a way to cut it into layers, and those cuts always have a bolt. In
the other patterns there are extra cuts that do not come from a point, and among those are the good ones. **In E8 there are no extra cuts.**
Mathematicians say that E8 is *its own dual*. In this family, only E8 is.

## 243 spheres

The second argument does not talk about layers at all. A computer solved the exact equations for a small piece of the E8 pattern.

- With 241 spheres, a little looseness is left at the edge.
- With one more, almost none.
- With 243, none. The spheres hold each other in place.

This is like a frame of beams that wobbles until the last two are bolted in. E8 has infinitely many spheres, but the same 243-sphere piece can be
placed around every point, so the whole pattern is locked too.

## If someone asks

| Question | Honest answer |
|---|---|
| What did you find? | Among one classical family of patterns, only E8's spheres are locked. The others can bend. |
| Is it new? | We don't know. We found no source, but we only searched arXiv and the open web. A specialist may know it. |
| Who proved it? | An AI assistant wrote the proof and the program in this project. No mathematician has checked them. |
| Has a computer checked the proof? | Only part of it. Lean, a program that checks every step, accepts the proof that E8 has no good cut (point 2 above). It also accepts the first half of point 1 for E8: a motion that repeats in a regular way is a shift of the whole pattern. It has not checked the other half, about motions that do not repeat. |
| What was known before? | That E8 is its own dual, and that it is rigid in some other senses. One step uses a theorem of Kastis and Power. |
| Can nothing move at all? | Moving, turning, resizing and inverting the whole picture is always allowed. For the endless pattern, no other movement can start, in the sense of first-order motions. |
| Does it hold for a small piece? | For the 243 spheres, yes, and more strongly: every arrangement close enough to the original is only a moved, turned, resized or inverted copy. For the 241-sphere piece, no: its edge is loose. |
| Does it say anything about physics, healing or the sacred? | No. It is a statement about points and spheres in eight dimensions. |

## Try it yourself

Draw a triangular grid. Pick any row direction and number the rows 0, 1, 2, 3, … Every neighbour of a point in row 5 is in row 4, 5 or 6. That is a good cut.

Now number the points differently: count columns of dots at right angles to a row. The neighbours of a point in column 5 are in columns 3, 4, 6 and 7. The two in
columns 3 and 7 are the bolts. In E8, every cut looks like the second one.
