# The Flower of Life in higher dimensions, and why E8 does not bend

**Among all (irreducible) root lattices from dimension 3 up, E8 is the only one whose endless Flower has no way to bend.**

Status: research snapshot, not a v0.1 receipt and not R2. The proof below is by hand and has not been
reviewed by a mathematician. Novelty is not claimed.

    python -m research.lab.flower_dimensions
    python -m unittest tests.test_flower_dimensions

![Which Flowers bend?](../research/renders/flower_dimensions.svg)

## The question

The [earlier notebook](EXPLORATIONS.md) found that the flat Flower of Life bends, and guessed that a Flower of
spheres in 3D would be stiff. The guess was partly wrong.

Take a lattice. Around each lattice point put the sphere through its nearest neighbours. In the plane this is the
Flower of Life. Allow every point to move, and every sphere to move and change size, to first order, as long as
each sphere keeps all its points. Which motions are there?

The lattices used are the *root lattices* A_n, D_n, E6, E7 and E8. A2 is the flat Flower. A3 is the
densest ball packing in 3D (face-centred cubic), with 12 neighbours. E8 has 240.

## The answer

Some motions are always there: the maps that turn spheres into spheres, (n+1)(n+2)/2 of them in dimension n ≥ 3.
The others are **slides**. Cut the lattice into parallel flat layers so that every neighbour of a point is in its own
layer or the next one on either side. Then push alternate layers in opposite directions.

**Theorem.** In dimension n ≥ 3, the motions of the endless Flower are exactly the sphere-preserving maps plus one slide
for each such cut.

| lattice | dimension | neighbours | sphere-preserving | slides |
|---|---|---|---|---|
| A3 = D3 | 3 | 12 | 10 | 7 |
| A4 | 4 | 20 | 15 | 15 |
| D4 | 4 | 24 | 15 | 12 |
| E6 | 6 | 72 | 28 | **27** |
| E7 | 7 | 126 | 36 | **28** |
| E8 | 8 | 240 | 45 | **0** |
| A_n | n | n(n+1) | (n+1)(n+2)/2 | 2ⁿ − 1 |
| D_n | n | 2n(n−1) | (n+1)(n+2)/2 | n + 2ⁿ⁻¹ |

The flat Flower also has 3 slides, plus 3 motions special to the plane, which make up its 6 extra motions.

These cuts are what Lie theory calls *minuscule coweights*, counted up to sign. That E8 has none is a standard
fact. The 27 and 28 are the same families that appear as the 27 lines on a cubic surface and the 28
bitangents of a quartic curve.

## Every slide is a real bend

Let neighbours be 1 apart and let κ be the squared distance between layers. Move whole layers so that the gaps become
p, q, p, q, …

**Every sphere keeps its points exactly when p·q = κ.**

*Proof.* Put a layer at height 0 and its neighbours at heights p and −q. By symmetry within the layers, the sphere's centre stays on
the vertical line, at height c. Neighbours in the same layer have squared distance 1 + c². Those above and below
have 1 − κ + (p − c)² and 1 − κ + (q + c)². The last two agree when c = (p − q)/2, and all three when pq = κ. ∎

So the gaps trade against each other at constant product, and all spheres stay equal. For the flat Flower κ = 3/4. For
the 3D ball packing κ = 2/3 (triangular layers, 4 ways) or 1/2 (square layers, 3 ways).

## Proof of the theorem

The proof is in [Why the E8 Flower cannot bend](E8_RIGID.md). It replaces an earlier and longer one that was on this page,
and it no longer needs the finite facts that the program here checks lattice by lattice. Those checks remain as a test of the result.

## Independent checks

- For patches of A3, A4, D4, D5 and E6 the program also solves the equations directly, without the
  theorem. The number of motions equals the number of known motions that can be told apart on the patch.
- `python -m research.lab.e8_rigid` does the same for E7 and E8. E7 gives 64 = 36 + 28. An E8 patch of 241 spheres gives 53, eight
  too many. Those eight live only at the edge, and two more spheres remove them. See [the page](E8_RIGID.md).

## Limits

- Motions are to first order. Each slide by itself is a real bend. Mixtures of slides are not settled. For E8, which has none,
  [more is true](E8_RIGID.md).
- The theorem is about endless Flowers. A finite piece can be looser at its edge.
- Only root lattices are covered. The Leech lattice, for example, is not.
- A related but different question, whether the balls touching a central ball can move, is treated in
  [Rigidity of spherical codes](https://arxiv.org/abs/1102.5060). What is known and what may be new is
  [listed here](E8_RIGID.md#what-is-known-and-what-may-be-new).

## Opinion

The flat Flower bends because it is made of rows. The more directions a lattice has, the more ways there are to see it as a
stack, until E8, where every direction is tied to every other and no stack is left. If "perfect" is to mean anything in
sacred geometry, "it cannot be changed without breaking" is a better definition than any ratio.
