# Why the E8 Flower cannot bend

**Around every point of the E8 lattice, put the sphere through its 240 nearest neighbours. Points and spheres may move, and spheres may
grow or shrink, as long as every sphere keeps its points. Then nothing can move except by maps that turn all spheres into spheres.
Of all irreducible root lattices from dimension 3 up, only E8 has this property.**

Status: research snapshot, not a v0.1 receipt and not R2. No mathematician has reviewed it. This page contains three arguments:
a proof by hand for all root lattices, a direct proof for E8 that Lean has checked completely, and an exact calculation for a finite piece of E8.

For a mathematician: [a two-page note](note/e8_note.pdf) ([source](note/e8_note.tex)). For everyone else: [the idea in plain words](E8_PLAIN.md).

    python -m research.lab.e8_rigid
    python -m unittest tests.test_e8_rigid tests.test_e8_lean
    python -m research.lean.check --toolchain DIR      # DIR: an unpacked Lean 4 release

## Setting

Λ is an irreducible root lattice of dimension n ≥ 3, so one of A_n, D_n, E6, E7, E8. R is its set of roots e, scaled so that
e·e = 2. They generate Λ, and two different, non-opposite roots have e·f = −1, 0 or 1. If e·f = −1, then e + f is a root.

The point p moves with velocity W(p). The sphere around c has centre velocity L(c), and ρ(c) is its radius times the growth of its radius.
"Every sphere keeps its points", to first order, says

    e·W(c+e) = e·L(c) + ρ(c)   for all c in Λ and e in R.        (1)

**Sphere-preserving motions** come from the maps that turn spheres into spheres (Möbius maps). They form a space of dimension
(n+1)(n+2)/2, which is 45 for n = 8.

A vector u ≠ 0 is called **minuscule** if e·u is −1, 0 or 1 for every root e. Such a u gives a **slide**:

    W(p) = (−1)^(p·u) u,   L = −W,   ρ = 0.

This satisfies (1). If e·u = 0, both sides are 0. If e·u = ±1, moving by e flips the sign of W. The vectors u and −u give the same slide up to sign.

## Theorem

1. Every motion of the endless Flower is, in exactly one way, a sphere-preserving motion plus a combination of slides,
   with one slide for each pair ±u of minuscule vectors.
2. There are no minuscule vectors exactly when Λ is its own dual. Among irreducible root lattices that is E8 alone.

Slides are more than first-order motions: [each one is a real bend](FLOWER_DIMENSIONS.md#every-slide-is-a-real-bend).

## Proof by hand

**Fact 0.** *Two orthogonal roots e, f have a common neighbour: a root g with e·g and g·f both non-zero.*
R is irreducible, so there is a chain from e to f of roots, each not orthogonal to the next. In a chain e, g, h, … with
e·h = 0, one of g ± h is a root, and it is not orthogonal to e. If h is followed by k with g·k = 0, that root is not orthogonal to k either.
So a chain with two or more roots in between can be shortened until only one is left. ∎

**Fact 1.** *A quadratic form q that is zero on all roots is zero.* Let b be its bilinear form. If e·f = −1, then e, f and e + f are roots, so
b(e, f) = 0. If e·f = 0, take g from Fact 0 and choose the signs of g and f so that e·g = g·f = −1. Then e + g + f is a root, so b(e, f) = 0. The roots span. ∎

**Fact 2.** *Let u ≠ 0, possibly complex, and let O be the set of roots with e·u ≠ 0. Then O generates Λ.* Let f be a root with f·u = 0. O is not empty; take
e in O. If e·f = ±1, then e ∓ f is in O, so f is a combination of roots in O. If e·f = 0, take g from Fact 0. If g is in O, use g instead of e. If
not, one of e ± g is a root in O that is not orthogonal to f; use that. ∎

**Fact 3.** *Suppose also that χ: Λ → {1, −1} is multiplicative and χ = −1 on O. Then e·u is the same up to sign for all e in O.*
If e, f are in O and e·f = ±1, then χ(e ∓ f) = 1, so the root e ∓ f is not in O, and e·u = ±f·u. If e·f = 0, take g from Fact 0. If g
is in O, use it as a stepping stone. If not, g·u = 0, and one of e ± g is a root in O that has the same product with u as e and is not orthogonal to f. ∎

**Step 1: pure waves.** Let W, L, ρ be multiplied by χ(e) when moving by e, where χ: Λ → C∖{0} is multiplicative. Write u, l, r for the values at 0. Equation (1)
for e and for −e gives

    χ(e) e·u = e·l + r   and   χ(e)⁻¹ e·u = e·l − r.        (2)

Multiply them: (e·u)² = (e·l)² − r². So the form (x·l)² − (x·u)² − (r²/2) x·x is zero on all roots, and by Fact 1 it is zero. If r ≠ 0, a
form of rank n ≥ 3 would have rank at most 2, which is impossible. So r = 0 and (x·l)² = (x·u)², which means l = u or l = −u. If u = 0 there is no motion.

- *l = u ≠ 0.* By (2), χ(e) = 1 on O. By Fact 2, χ = 1 everywhere. This is a translation.
- *l = −u ≠ 0.* By (2), χ = −1 on O, so χ = ±1 everywhere by Fact 2. By Fact 3 we can scale u so that e·u is −1, 0 or 1 for all roots. Then u is minuscule and
  χ(p) = (−1)^(p·u). This is a slide.

*Different pairs ±u have different χ.* If u and v are minuscule with the same χ, both have products ±1 with exactly the same roots, those with χ = −1. Take such a root e. For one
choice of sign w = u ± v has e·w = 0. If w ≠ 0, then χ = −1 on all roots not orthogonal to w, so by Fact 3 a multiple w′ of w is minuscule.
The maps χ and (−1)^(p·w′) agree on the roots not orthogonal to w, so by Fact 2 everywhere. But χ(e) = −1 while e·w′ = 0. So w = 0. ∎

**Step 2: from waves to all motions.** Only finitely many χ occur. Equations (1) are linear and the same at every point. By a theorem of Kastis and Power, every motion is then a finite sum
of terms χ × polynomial, and the space of motions is finite-dimensional. (Their theorem is stated for bars and joints. The reason is general: the motions are dual to a finitely generated
module over the Laurent polynomials, which here has finite support and so finite length.) Look at one such term, with top degree d.

- *χ = 1.* Adding (1) for e and for −e gives e·(W(c+e) − W(c−e)) = 2ρ(c). In top degree, e·∂ₑW is the same for all roots e. By Fact 1 the top part of W is a conformal Killing
  field. For n ≥ 3 those have degree at most 2 (Liouville), so d ≤ 2. Then W(c+e) − W(c−e) = 2∂ₑW(c) exactly, and all of W is a conformal Killing field: a sphere-preserving
  motion. W determines L and ρ.
- *χ a slide with vector u.* Write W = χP, L = χQ, ρ = χσ, and let d be the largest degree in P, Q and σ. In degree d the equations are those of Step 1, so the top part of P is f u with a polynomial f, and σ has degree below d. Then
  χ(e)(e·u) ∂ₑf equals the degree d−1 part of σ for every root e. Some root has e·u = 0: O spans, so take e, f in O that are not multiples of each other. If e·f = ±1, then e ∓ f is such a root,
  as in Fact 3. If e·f = 0, take g from Fact 0. Either g is such a root, or g is in O and the first case applies to e and g. So that part of σ is 0, and ∂ₑf = 0 for all e in O. These span, so f is constant and d = 0. This is a multiple of the slide. ∎

**Part 2 of the theorem.** *If Λ is not its own dual*, take a coset of Λ in the dual lattice Λ′ other than Λ, and its shortest vector u. For every root e, |u − e|² ≥ |u|² gives e·u ≤ 1, and
the same for −e. So u is minuscule. *If Λ = Λ′*, a minuscule u would be in Λ, because its products with the roots are whole numbers. Write u as a sum of as few roots as possible, e₁ + … + e_k. No
two of them have negative product, or they could be replaced by one root or none. So e₁·u ≥ 2, a contradiction.

A root lattice of determinant 1 is its own dual. The determinants are n + 1 for A_n, 4 for D_n, 3 for E6, 2 for E7 and **1 for E8**. ∎

The number of slides is half the number of minuscule vectors: 2ⁿ − 1 for A_n, n + 2ⁿ⁻¹ for D_n, 27 for E6, 28 for E7, 0 for E8.

## A direct proof for E8, checked by Lean

This second proof is for E8 only. It uses neither waves nor the theorems of Kastis–Power and Liouville, and **Lean has checked all of it**. All products are with lattice points, so x·W(p) stands for a number.

**A. Make the middle stand still.** Subtract the sphere-preserving motion with t = W(0), k = (L(0) − W(0))/2, s = ρ(0)/2 (formula below). Now W(0) = L(0) = 0 and ρ(0) = 0. Call such a motion *still*.

**B. In E8, W(−e) = −W(e) for every root e.** Let θ be the highest root and b₂ the second simple root. An explicit sum of 238 equations (1) and their mirror images under p → −p
gives 4 b₂·(W(θ) + W(−θ)) = 0; everything else cancels. A computer search found it, and it is written out in [`Certificate.lean`](../research/lean/Certificate.lean). Reflections that fix θ carry b₂ to b₁, …, b₇. Also
θ·W(±θ) = 0, by (1) at the middle. As b₁, …, b₇ and θ span the space, W(θ) + W(−θ) = 0. Reflections carry θ to every root. *This is the only step that needs E8. A slide breaks it.*

**C. The neighbours of the middle only rotate: e·W(f) = −f·W(e) for all roots e, f.** Let a, b be roots with a·b = −1, so that d = a + b is a root.
1. *f·L(c) = −c·W(f) if c·f = ±1, and ρ(c) = c·L(c).* This is (1) for the sphere around c and the points 0 and ±f. So L(−c) = −L(c) and ρ(−c) = ρ(c).
2. *ρ = 0 on the roots.* By 1, ρ(a) + ρ(b) + ρ(a+b) = 0. For a chain a, g, c this gives ρ(a) = ρ(c), so orthogonal roots have equal ρ. Take a root orthogonal to a and b: all four values are equal, so they are 0. Then ρ is 0 on every root.
3. *L(c) = W(c) for every root c.* Let σ(x, y) = y·L(x) + x·L(y). By 1, y·(L(x) − W(x)) = σ(x, y) if x·y = ±1, and x·(L(x) − W(x)) = 0. In the triangle a, b, d this gives σ(a,d) = σ(a,b), σ(b,d) = σ(a,b) and σ(a,d) + σ(b,d) = 0. So σ(a,b) = 0.
4. If e·f = ±1, the claim is 1 and 3. If e·f = 0, then (1) for the spheres around e and f gives (e+f)·W(e+f) = f·W(e) + e·W(f). The left side is the same for every way of writing e + f as a sum of two orthogonal roots. In a chain e, g, f there are three such points, and with
   the signs from B the common value equals its own negative.

By C, e → x·W(e) is additive on the roots, for every x.

**D. The rotation spreads.** Suppose W(c+e) = W(c) + W(e) for all roots e, and let a be a root. The spheres around c and c + a share the points c + a + e with e·a = −1 and the point c. By (1) these give L(c+a) = W(c+a) and ρ(c+a) = 0.
So the motion seen from c + a is still, and B and C apply to it. Its rotation agrees with the first one on the roots e with e·a = −1, which generate the lattice. So it is the same rotation. As the roots generate E8, W is additive everywhere, with p·W(p) = 0. ∎

Together with A this is the complete list of motions, with t, k vectors, s a number and A antisymmetric:

    W(p) = t + s p + A p + 2(k·p) p − (p·p) k,     L(c) = W(c) + 2k,     ρ(c) = 2s + 4 k·c

They have 8 + 8 + 1 + 28 = 45 parameters.

## What Lean has checked

[Lean](https://lean-lang.org) is a program that accepts a proof only if every step follows. The proofs use no library.

**The theorem for the endless E8 Flower**, in [`research/lean/Rigid.lean`](../research/lean/Rigid.lean), by the direct proof above:

| Lean name | what it says |
|---|---|
| `Motion` | the definition: equation (1). `W p x` stands for x·W(p) and `L c x` for x·L(c) |
| `SpherePreserving` | the formulas for W, L and ρ above |
| **`e8_rigid`** | **every motion of the endless E8 Flower is sphere-preserving** |
| `rigid_of_odd` | A, C and D for any root lattice with enough room, if B holds there |
| `certificate_sum` | the sum in B |
| `all_occur`, `good_cut_bends` | checks on the definitions: all these motions do occur, and a lattice with a good cut has a motion that is not of this form |

Lean has also checked these parts of the first proof:

**E8 has no minuscule vector**, in [`research/lean/E8Cut.lean`](../research/lean/E8Cut.lean):

| Lean name | what it says |
|---|---|
| `self_dual` | E8 is its own dual: every additive numbering f of its points by whole numbers is f(x) = u·x for a point u of E8 |
| `nearest` | no point other than 0 is closer to 0 than the points e with e·e = 2 |
| `isSum`, `merge`, `bolt_of_sum` | every point is a sum of roots, and in a shortest sum no two roots have a negative product |
| `every_cut_has_a_bolt` | if an additive f is not zero everywhere, some root e has f(e) ≥ 2 |
| `no_good_cut` | if f(x + e) and f(x) never differ by more than 1, then f is zero everywhere |
| `e7_has_a_good_cut` | a check on the definitions: for E7 such an f exists |

A minuscule vector u would give f(x) = x·u. This f is additive, and it takes whole values because the roots generate E8. So `no_good_cut` rules it out.

**Step 1 for E8**, in [`research/lean/Waves.lean`](../research/lean/Waves.lean):

| Lean name | what it says |
|---|---|
| `Wave` | the definition: equation (1) for a motion multiplied by χ(e) when moving by e. `U e` stands for e·u and `V e` for e·l |
| `common`, `Wave.no_growth`, `Wave.sign`, `Wave.level` | Fact 0; r = 0; l = u or l = −u; Fact 3 |
| `Wave.shift_or_slide` | every wave has r = 0 and is a translation or the slide of a good cut (or nothing moves) |
| `slide`, `shift` | the converse: every good cut does give a slide, and a translation is a wave |
| `same_parity` | different pairs ±u have different χ |
| `e8_only_shifts` | for E8, the only waves are translations |
| `e7_has_a_slide`, `e8_has_a_shift` | checks on the definitions: E7 has a slide that moves something, and E8 has a translation that does |

These hold with numbers from any field of characteristic 0, such as the complex numbers. `Wave.shift_or_slide` is proved from a list of properties, `RootLattice`. **Lean has checked that E8 has them,
but not yet that A_n, D_n, E6 and E7 do.**

The proofs rest only on Lean's three standard axioms. All files pass on Lean 4.35.0, where nanoda, a checker written separately from Lean's own, accepts them too. The first one, `E8Cut.lean`, also passes
on Lean 4.15.0. **The definitions are the part a reader still has to trust.** Tests compare the lattice with E8 and add up the certificate without using Lean; `Motion` and `SpherePreserving` have to be compared with (1) and the formulas by eye.

**Lean has not checked** Step 2 of the first proof, the statement about the other lattices, the 243-sphere calculation, or the consequences drawn from it. The theorem is about first-order motions; Lean says nothing about large ones.

## A separate argument: 243 spheres are enough

This part uses none of the above. Take the E8 sphere around 0, those around its 240 neighbours, and two more, around two non-opposite points of the second
shell (e·e = 4). They pin 1 + 240 + 2160 = 2401 lattice points. Equations (1) for these spheres and points are a finite linear system. Solved exactly:

| piece of the E8 Flower | motions |
|---|---|
| 241 spheres: the middle and its neighbours | 53 = 45 + 8 |
| 242 spheres: one more, around p₁ | 46 = 45 + 1 |
| **243 spheres**: one more, around p₂ | **45** |

The ranks are computed modulo 1009. A rank modulo a prime can only be too small, so the number of motions can only come out too large. The 45 sphere-preserving
motions always exist, so 45 is exact.

*The eight.* For each vector u, the 241-sphere piece has one extra motion: the middle moves by 2u, its neighbours stay, and each point p of the second shell
moves by (p·u)p − 2u. The sphere around p₁ allows this only if u is a multiple of p₁. So a second sphere kills it.

**Consequence 1: the 243 spheres are really rigid, not only to first order.** *Every arrangement of these 243 spheres and 2401 points that is close enough to the original one, with the same points on
the same spheres, is its image under a Möbius map.* The arrangements are the zero set of smooth equations whose derivative has a 45-dimensional kernel, so near the original they lie in a 45-dimensional
smooth surface. The Möbius images already form a 45-dimensional surface inside the zero set. So near the original the two are the same. ∎

**Consequence 2: E8 again.** *An endless arrangement with the incidences of the E8 Flower, in which every translate of the 243-sphere piece is, up to a Möbius map, close enough to the original, is a
Möbius image of the E8 Flower.* By Consequence 1 each piece is a Möbius image. The pieces around 0 and around a root e share 0, e and all roots f with e·f = 0. These lie on no common sphere, since
0, f and −f are on a line, and on no hyperplane. A Möbius map fixing all of them is the
identity, so neighbouring pieces use the same map. ∎ The same argument with first-order motions gives the theorem for E8 without Steps 1 and 2.

As a control, the same program on E7 (127 spheres) finds 64 = 36 + 28 motions: the 36 sphere-preserving ones and the 28 slides.

## What is known, and what may be new

The search covered arXiv and the open web, in two sessions. Books and paywalled journals were not searched.

| ingredient | status |
|---|---|
| Finitely many waves imply finitely many motions, each a sum of wave × polynomial | Known: [Kastis and Power](https://arxiv.org/abs/1802.00980), Theorems 3.4 and 3.5, after Lefranc |
| Counts of minuscule vectors; E8 has none because it is its own dual | Textbook Lie theory, see [these MIT notes](https://ocw.mit.edu/courses/18-755-lie-groups-and-lie-algebras-ii-spring-2024/mit18_755_s24_lec04.pdf) |
| Smooth maps preserving spheres in dimension ≥ 3 are Möbius maps | Liouville, 1850 |
| A discrete Liouville theorem for triangulated domains | Known, for a different notion based on edge lengths: [Pinkall and Springborn](https://arxiv.org/abs/1911.00966) |
| E8 is a "rigid lattice" | Known in a different sense, due to Baranovskii and Grishukhin: only linear maps of the whole lattice are allowed. In that sense D_n (n ≥ 4), E6 and E7 [are rigid too](https://arxiv.org/abs/math/0202096), so it does not single out E8 |
| The 240 balls touching one ball in E8 cannot move | Known: [Cohn, Jiao, Kumar and Torquato](https://arxiv.org/abs/1102.5060). It holds for D_n (n ≥ 4), E6 and E7 too, and concerns touching balls, not spheres through points |
| Motions of the Flower of a root lattice are Möbius motions plus one slide for each pair of minuscule vectors | **No source found** |
| 243 spheres of the E8 Flower are rigid | **No source found** |

"No source found" is weak evidence. The proof is short and uses standard tools, so a specialist may know the result, or consider it an exercise.

## Limits

- No mathematician has checked any of this. The same AI assistant wrote the proofs, the Lean files, the program and the tests.
- Lean checks the theorem for the endless E8 Flower. The program checks the counts and the finite pieces. For the other lattices, nothing but reading checks the hand proof.
- "Close enough" in the consequences is not made explicit. Nothing is claimed about arrangements far from the original.
- 243 is enough. It is not claimed to be the smallest number.
- Only root lattices are treated.
