# SMC Reference Kernel v0.1 — Objects and Results

Each object goes through the same steps: **specification → exact construction →
deterministic checks → receipt → witness**. All numbers below come from committed
receipts in `receipts/`. Witness coverage is recorded separately in
`receipts/REPRODUCTION.json` so the original object receipts remain immutable.

## Geometry

### `SGC.PENTAGRAM.PHI` — MATH · 15/15 · witness AGREE
Field Q(√5)(√(10+2√5)); the vertices are exact. The kernel **verifies** they form a regular
pentagon: all on the unit circle, an exact 72° rotation maps each vertex to the next,
convex, equal sides and equal diagonals. Then:

* (diagonal/side)² = (3+√5)/2 = φ², so diagonal/side = φ
* along one diagonal P0–X–Y–P2: |P0Y|/|P0X| = |P0X|/|XY| = |P0P2|/|P0Y| = φ, and |P0Y| equals the side (Euclid XIII.8)
* the inner pentagon is regular, and outer side/inner side = φ²

*Witness:* works in Z[φ] arithmetic and uses no sines. It gets the X parameter from the line
x = cos 72° and the Y parameter from reflection symmetry, instead of intersecting lines.

### `SGC.VESICA` — MATH · 6/6 · witness AGREE
Field Q(√3). The two intersection points are on both circles and are the *only* ones (radical
axis x = ½, y² = ¾). There are two equilateral triangles, (height/width)² = 3, and the rhombus area is √3/2.
The lens area 2π/3 − √3/2 is transcendental, so it is recorded in `notes` and **not certified**.

*Witness:* integer lattice at scale 2, tracking y² = 3 directly.

### `SGC.PLATONIC` — MATH · 66/66 · witness AGREE
The kernel is given only vertex sets. It **derives** faces by exact convex-hull enumeration
over Q(√5) and edges as pairs of vertices shared by two faces. Every solid satisfies
V − E + F = 2, has uniform faces and vertex degree, equal edges, vertices on a sphere and
cyclic (hence regular) faces. Duals built from face centroids swap (V, F) and reverse the
Schläfli symbol: tetra self-dual, cube ↔ octa, dodeca ↔ icosa. Enumerating
(p−2)(q−2) < 4 gives exactly five symbols, with the search bound justified in the code.

*Witness:* graph theory instead of hulls. Edges are the minimum-distance pairs, faces are the
girth cycles, and the dual is the face-adjacency graph.

## Gematria & Encoding

### `GEC.HEBREW.SYSTEMS` — COMPUTATIONAL · 16/16 · witness AGREE
Normalization profile `HEB-NFKD-CONSONANTAL/1`: decompose presentation forms, strip niqqud
and cantillation, keep final forms, report every removed code point. Named systems:
`HECHRACHI`, `GADOL`, `KATAN`, `SIDURI`, `ATBASH>HECHRACHI`, `ALBAM>HECHRACHI`.
Test vectors: יהוה = 26, אחד = אהבה = 13, יין = סוד = 70, שלום = 376 / 936 (gadol) / 16 (katan) / 52 (siduri).

*Witness:* builds every table from Unicode code-point arithmetic, value(n) = (n mod 9 + 1)·10^⌊n/9⌋,
and normalizes with NFKD→NFKC.

### `GEC.STATS.DEMO` — STATISTICAL · witness AGREE (exact parts recomputed; Monte Carlo protocol replayed)
Preregistered in `data/prereg_gec_stats_demo.json`, with its digest bound into the receipt. Seven
tests: null A (shuffle letters across the corpus) for each of the 6 systems, plus null B (permute the
22 values among the letters), 2000 trials each, BH at q = 1/20.

| system | observed pairs | null A mean | p |
|---|---|---|---|
| HECHRACHI | 10 | 13.1 | 0.84 |
| GADOL | 5 | 13.0 | 1.00 |
| KATAN | 253 | 245.8 | 0.36 |
| SIDURI | 89 | 80.9 | 0.22 |
| ATBASH | 16 | 13.2 | 0.26 |
| ALBAM | 7 | 13.9 | 0.98 |
| HECHRACHI vs null B | 10 | 11.6 | 0.67 |

**No test rejects.** The demo corpus has *fewer* standard-value coincidences than chance.
**Look-elsewhere:** from just 89 words, 200 two-word phrases across the 6 systems sum to 26,
and 108 sum to 70. Every additive system is permutation-invariant, so anagrams *always*
collide. Scope: a demo list with no textual provenance. This says nothing about any text.

## Exceptional mathematics

### `EXM.HURWITZ_LADDER` — MATH · 19/19 · witness AGREE
Cayley–Dickson over Q. Each property is checked **exhaustively** on the basis using
multilinearity and polarization, so a pass is an exact finite verification and a failure
comes with an explicit counterexample:

| | dim | comm. | assoc. | altern. | composition |
|---|---|---|---|---|---|
| R | 1 | ✓ | ✓ | ✓ | ✓ |
| C | 2 | ✓ | ✓ | ✓ | ✓ |
| H | 4 | ✗ e₁e₂ | ✓ | ✓ | ✓ |
| O | 8 | ✗ | ✗ (e₁,e₂,e₄) | ✓ | ✓ |
| S | 16 | ✗ | ✗ | ✗ | ✗ — zero divisor (e₁+e₁₀)(e₄−e₁₅) = 0 |

The octonion unit triples form the Fano plane S(2,3,7). Inverse, conjugation
anti-automorphism, Moufang and flexible laws are checked on samples, and are labeled as samples.
Hurwitz's theorem itself (that these are *all* the normed division algebras) is cited, not re-proved.

*Witness:* explicit R, C and Hamilton formulas; octonions from the Fano rule eᵢeᵢ₊₁ = eᵢ₊₃
(mod 7); sedenions from a *different* Cayley–Dickson convention (Baez).

### `EXM.DERIVATIONS` — MATH · witness AGREE
Exact nullity of the linear system D(xy) = D(x)y + xD(y): **dim Der = 0, 0, 3, 14** for
R, C, H, O. 14 = dim g₂. The kernel **does not** verify the isomorphism with g₂, or anything
about the group G₂.

### `EXM.DERIVATIONS.SEDENION` — MATH · witness AGREE
dim Der(S) = 14, consistent with Der(S) ≅ Der(O) (Schafer 1954).

*Witness:* independently derives the signed multiplication table from the witness package's
Baez-convention sedenion product, builds the full derivation equations over Q, and computes
their sparse exact row-echelon rank. No primary-kernel code is imported.

## Firewall

### `FW.SELFTEST` — COMPUTATIONAL · 10/10 · witness AGREE
Each of the six named forbidden promotions is rejected *by name*. Interpretation,
speculation and warranted mathematics are accepted.

*Witness:* a separate compact policy evaluator re-expresses the public firewall rules
without importing the primary firewall implementation and reproduces the nine case outcomes.

## Reproduction status

The internal witness now reports:

* **9 AGREE**
* **0 DISAGREE**
* **0 UNWITNESSED**
* **0 WITNESS_SELF_CHECK_FAILED**

This is still **R1**, not R2, because both implementations were produced within the same
project/authoring process. CI runs the witness on Python 3.11, 3.12 and 3.13 and requires
the regenerated `receipts/REPRODUCTION.json` to be byte-for-byte identical to the committed report.

## Not done (next candidates)

* **R2 reproduction**: someone outside this project implements against `docs/RECEIPTS.md`
* Lean 4 artifacts for the pentagon ratio and the Platonic classification
* a provenance-bearing corpus (an edition, a manuscript id) to replace DEMO-CORPUS/0
* Penrose tilings (exact in Q(√5)), H₃(O) / Albert algebra, Spin(8) triality
