# The symmetries of the Albert algebra are F₄

**The 52-dimensional algebra of symmetries of the 3 × 3 octonion matrices is the compact Lie algebra f₄. This is an exact check, not a
match of dimensions.**

Status: research snapshot. The theorem is classical (Chevalley and Schafer, 1950); what is here is a rerunnable check built on
this repository's own octonions. Not a v0.1 receipt and not R2.

    python -m research.lab.albert_f4
    python research/check_albert_f4.py
    python -m unittest tests.test_albert_f4 tests.test_albert_f4_certificate

## The question

The Albert algebra is the 27-dimensional space of 3 × 3 Hermitian matrices of octonions, with the product (XY + YX)/2. A
*derivation* is a linear map D with D(xy) = D(x)y + xD(y): an infinitesimal symmetry. The derivations have dimension 52, and so
does f₄. But equal dimensions prove nothing by themselves. The bracket [D, E] = DE − ED has to be identified too.

## The argument

Whole numbers and fractions only.

1. **There are exactly 52.** The program finds 52 independent derivations, all commutators of two multiplications, and checks the
   product rule for each. The linear equations for a derivation leave room for at most 52.
2. **They form a Lie algebra.** Every bracket of two of them is written exactly in terms of the 52.
3. **It is compact and semisimple.** The Killing form trace(ad D · ad E) is negative definite: exact elimination gives 52 negative
   pivots out of 52.
4. **Its rank is at most 4.** In a semisimple Lie algebra, what commutes with any one element has at least the dimension of the
   rank. For one chosen element that dimension is at most 4.
5. **Only f₄ is left.** By the classification, the largest simple algebras of rank 1, 2, 3 and 4 have dimensions 3, 14, 21 and
   52, and the next one of rank 4 has 36. Splitting rank 4 into smaller parts gives at most 28. So dimension 52 with rank
   at most 4 forces f₄, and a negative definite Killing form makes it the compact one. ∎

Some ranks are computed modulo the prime 1,000,003. That is safe here: a rank modulo a prime is never larger than the true
one, so "independent" and "at most" stay true.

As a cross-check, a separate floating-point run, not in the repository, found 48 roots: 24 long and 24 short, with squared
lengths in the ratio 2 : 1. That is the root system of F₄.

## The certificate

You do not have to trust the program. It writes a [certificate](../research/results/albert_f4_certificate_v0.1.json): an octonion
table, the 52 matrices, and the bracket of every two of them. `research/check_albert_f4.py` checks it with none of
this repository's code. It trusts nothing in the file:

- **The octonions.** It checks that lengths multiply and that there is a unit. By Hurwitz's theorem that is enough for a real
  8-dimensional algebra to be the octonions, whatever signs were chosen.
- **The rest.** It builds the Albert product itself, then checks the product rule, independence, the bound of 52, every bracket, the
  Killing form and the rank. It uses another elimination method and another prime (2,147,483,647).

Both programs exit with an error when any step fails. Forged certificates are part of the tests.

**What this is not.** The same author, an AI assistant, wrote both programs. That guards against slips in the code, not against a shared
misunderstanding. An independent reproduction would be someone else writing their own checker from this page.

## Where it sits

- The octonions come from the frozen kernel (`smc/exceptional/cayley_dickson.py`), which is only read.
- An independent construction of the same algebra, with an exhaustive check of the Jordan identity, is in draft pull request #9. It
  notes, rightly, that dimension 52 alone does not identify f₄. This page fills that gap.

## Limits

- Step 5 uses the classification of simple Lie algebras as a known theorem. It is not reproved.
- The write-up is unreviewed. Novelty is not claimed, and nothing here says anything about physics.
