# SacredGeoCore

**Exact mathematics, exceptional symmetry and evidence-governed research.**

Current baseline: Sacred Mathematics Core reference kernel v0.1.

> **Construct first. Verify second. Interpret third.**
> *Meaning may motivate inquiry. It cannot manufacture evidence.*

SacredGeoCore is the exact-mathematics and computational verification component of a
proposed CMA mathematical assurance ecosystem. Its committed reference kernel covers
geometry, gematria and exceptional algebra. Mathematical constructions and canonical
receipt invariants use exact arithmetic and deterministic checks. A separate
implementation-diverse witness re-derives the nine committed objects. The typed
**Claim Firewall** separates mathematical evidence, empirical investigation and
interpretive research.

The broader program explores exceptional symmetry, sacred geography, computational
theology, symbolic research and AI-assisted discovery. These are research directions,
not assertions that physical or metaphysical claims have been demonstrated.

## Development status — 2026-12-07

**Main contains the v0.1 reference kernel, the merged Sacred Geo changes (#6 and #28), and non-promoting audit/protocol tools (#30 and #31).** These auxiliary tools do not alter historical receipts, establish R2, or approve new evidence-bearing random streams. Remaining research work stays on the linked branches.

| Workstream | Development status |
|---|---|
| [PR #4 — formal verification and witness hardening](https://github.com/ryansctt1994-sudo/SacredGeoCore/pull/4) | Draft; predates the attestation and receipt-boundary gates and does not yet pass them on main |
| [PR #5 — LOOM research bridge](https://github.com/ryansctt1994-sudo/SacredGeoCore/pull/5) | Draft; exact aggregation correction integrated; post-merge sweep and kernel CI passed at bcc272a; newer metadata gate pending CI |
| [PR #6 — sacred geography](https://github.com/ryansctt1994-sudo/SacredGeoCore/pull/6) | **Merged into main** on Dec 7 (9b1a9c1); exact degeneracies and nonfinite coordinates rejected; issue #14 closed |
| [PR #8 — R2 intake](https://github.com/ryansctt1994-sudo/SacredGeoCore/pull/8) | Draft; strict JSON wire validation passed; not independent reproduction |
| [PR #9 — Albert algebra](https://github.com/ryansctt1994-sudo/SacredGeoCore/pull/9) | Draft; branch CI passed; 27 coordinates, 98,658 polarized Jordan cases, exact derivation nullity 52 |
| [PR #10 — external research ecosystem](https://github.com/ryansctt1994-sudo/SacredGeoCore/pull/10) | Draft; research registry and interoperability work |
| [PR #11 — exact rational aggregation](https://github.com/ryansctt1994-sudo/SacredGeoCore/pull/11) | Merged into the LOOM development branch, not main; issue #12 remains open |
| [PR #25 — candidate typed evidence](https://github.com/ryansctt1994-sudo/SacredGeoCore/pull/25) | Draft; no R2 or v0.1 receipt migration |
| [PR #26 — FORGE static dependency audit](https://github.com/ryansctt1994-sudo/SacredGeoCore/pull/26) | **Merged into LOOM development branch**, not main; static controls do not provide runtime isolation |
| [PR #30 — candidate versioned sampling](https://github.com/ryansctt1994-sudo/SacredGeoCore/pull/30) | **Merged into main** as an optional, unratified protocol with deterministic reference vectors; legacy sampling unchanged |
| [PR #31 — receipt import boundary](https://github.com/ryansctt1994-sudo/SacredGeoCore/pull/31) | **Merged into main**; new static dependency and declared input guard; complete runtime attestations remain open in issue #29 |
| [PR #24 — boolean receipt checks](https://github.com/ryansctt1994-sudo/SacredGeoCore/pull/24) | Draft; changes `smc/receipts.py`, so it needs an explicitly reviewed attestation update before merging |
| [PR #33 — SHA-256 inventory](https://github.com/ryansctt1994-sudo/SacredGeoCore/pull/33) and [PR #34 — container conformance](https://github.com/ryansctt1994-sudo/SacredGeoCore/pull/34) | **Merged into main**; see "Additional assurance checks" below |
| [Issue #27 — near-singular geodesic stability](https://github.com/ryansctt1994-sudo/SacredGeoCore/issues/27) | PR #28 merged: guarded nominal bearings; actual SG-001 H3 integration and calibration remain open |

The Albert derivation dimension agrees with that of the compact Lie algebra f4;
dimension alone does not identify Lie brackets or establish isomorphism.

### Adversarial audit and correction

The November 30 audit found two failures of twelve-decimal rounding in 11,200
field cases, despite passing CI at the original experiment parameters. The
exact-rational correction preserves both negative controls. The full sweep
passed on CPython 3.11, 3.12 and 3.13 (33,600 field/runtime comparisons) and
again on the integrated LOOM branch at bcc272a.

- [Completed integrated sweep](https://github.com/ryansctt1994-sudo/SacredGeoCore/actions/runs/46526088087)
- [Completed integrated kernel CI](https://github.com/ryansctt1994-sudo/SacredGeoCore/actions/runs/46526088136)
- [Original adversarial evidence](https://github.com/ryansctt1994-sudo/SacredGeoCore/tree/grok/sweep-2026-11-30)
- [Audit issues #12–#23](https://github.com/ryansctt1994-sudo/SacredGeoCore/issues?q=is%3Aissue+%22%5BAudit%5D%22)

The sweep establishes agreement within the tested grid, not universal runtime
determinism. The corrected aggregation exists on the LOOM branch, not main. Versioned sampling, typed canonical encoding, transitive dependency
isolation, historical provenance and statistical-control redesign remain open.
The candidate research metadata contract in PR #5 covers eleven current records
and requires explicit assumptions, method, negative controls, uncertainty,
evidence ceiling and reproduction status. It does not certify their substantive
truth or authorize promotion.

### Research roadmap

1. Review and consolidate the development branches without weakening the reference baseline.
2. Complete independent R2 reproduction and machine-checked mathematical correspondence.
3. Harden claim metadata, deterministic sampling, typed encoding and isolation.
4. Expand Albert algebra toward explicit F4 structure, triality, the Cayley plane and the magic square.
5. Extend controlled empirical, formal-theological and dynamical research through scoped adapters.

## Run the committed reference kernel

```
python -m smc build       # build all receipts + renders
python -m smc verify      # rebuild; require byte-identical receipts
python -m smc reproduce   # run the isolated witness; compare invariant digests
python -m unittest discover -s tests -t .
```

Pure Python 3.11+ standard library. No dependencies, so the trusted base is this code plus CPython.

## What v0.1 establishes

| object | type | checks | witness |
|---|---|---|---|
| `SGC.PENTAGRAM.PHI` — diagonal/side = φ, golden cuts, exact in Q(√5)(√(10+2√5)) | MATH | 15/15 | AGREE |
| `SGC.VESICA` — two equilateral triangles, h/w = √3, exact in Q(√3) | MATH | 6/6 | AGREE |
| `SGC.PLATONIC` — 5 solids from vertex sets: hull, Euler, regularity, duality, "exactly five" | MATH | 66/66 | AGREE |
| `GEC.HEBREW.SYSTEMS` — normalization + 6 named gematria systems | COMPUTATIONAL | 16/16 | AGREE |
| `GEC.STATS.DEMO` — preregistered null models + BH correction + look-elsewhere | STATISTICAL | 5/5 | AGREE |
| `EXM.HURWITZ_LADDER` — R→C→H→O→S properties, exhaustive; Fano plane; sedenion zero divisor | MATH | 19/19 | AGREE |
| `EXM.DERIVATIONS` — dim Der = 0, 0, 3, **14** (= dim g₂) | MATH | 4/4 | AGREE |
| `EXM.DERIVATIONS.SEDENION` — dim Der(S) = 14 | MATH | 1/1 | AGREE |
| `FW.SELFTEST` — 6 forbidden promotions rejected by name; direct + transitive poisoning; reason codes | COMPUTATIONAL | 15/15 | AGREE |

The internal implementation-diverse witness covers **9/9 objects with strengthened semantics**.
The firewall witness reproduces reason codes and upstream poisoning, not just accept/reject
booleans. The sedenion witness differs from the primary in both algebra construction and rank
algorithm (fraction-free Bareiss over Z). Each witness has a mutation test proving it can
disagree. This is still **R1**: both implementations come from the same project and authoring
process. It is not R2 independent reproduction.

Two results worth noticing:

* **The observed gematria collision count is below the null mean.** The corpus has 10
  equal-value pairs under the standard system, against 13.1 expected under a letter-shuffle
  null (p ≈ 0.84); this does not establish an unusually low collision rate. Yet 200 two-word phrases from the same 89 words "hit" 26 across the six
  systems. That is the look-elsewhere effect, now measured.
* **The Cayley–Dickson property ladder is checked exactly.** The quaternion step loses
  commutativity, the octonion step loses associativity, and the sedenion step loses
  alternativity and norm multiplicativity. The derivation algebra of O has
  dimension 14, computed as the exact nullity of a 512×64 linear system over Q.

<p align="center"><img src="renders/pentagram.svg" width="360"> <img src="renders/vesica.svg" width="420"></p>

## Research result: Metatron's Cube

It is often said that all five Platonic solids are inside Metatron's Cube. Exactly three are:
the tetrahedron, cube and octahedron. The icosahedron and dodecahedron cannot be, in any
projection, because their pentagons need √5 and the figure's points are rational in lattice
coordinates. See [the write-up and proof](docs/METATRON_CUBE.md). This is a research
snapshot outside the v0.1 receipts, not an R2 result.

<p align="center"><img src="research/renders/metatron_platonic.svg" width="640"></p>

## Research result: from the icosahedron to E8

Starting from the kernel's own icosahedron, exact integer arithmetic builds the 240 roots of
E8: the 120 quaternions of its rotations, plus the same 120 divided by φ. The same doubling
turns the pentagon into A4 and the icosahedron's 15 mirrors into D6, and the resulting E8 matches
the one inside the octonions. This is known mathematics, recomputed here, not a new theorem.
See [the write-up](docs/ICOSAHEDRON_TO_E8.md).

<p align="center"><img src="research/renders/icosahedron_e8.svg" width="480"></p>

## Research result: exact Sri Yantras in whole numbers

The nine interlocking triangles can meet perfectly with every coordinate a whole number. Three
examples obey all 21 contact rules exactly and cut into the traditional 43 small triangles.
A perspective symmetry turns each one into infinitely many more.
See [the equation, proof and limits](docs/SRI_YANTRA.md).

<p align="center"><img src="research/renders/sriyantra_exact.svg" width="480"></p>

## Research result: one Sri Yantra meets the extra conditions

Kulaichev's four further conditions, as read in the write-up, have exactly one solution. It cannot
be drawn with straightedge and compass (one of its numbers has degree 174), and it misses the traditional
43-triangle pattern by 0.035% of the diameter. The proof is by computer and awaits outside review.
See [the conditions, proof and limits](docs/SRI_YANTRA_UNIQUE.md).

<p align="center"><img src="research/renders/sriyantra_unique.svg" width="480"></p>

## Exploration: the Flower of Life bends

Four guesses, written down and then tested. The Flower of Life is not rigid: it can bend with every meeting point
intact, in exactly 6 ways beyond the usual circle-preserving maps. A Sri Yantra with exactly golden
large triangles exists. And φ to three digits is no evidence of design, since random diagrams match dull
numbers just as often. See [the notebook](docs/EXPLORATIONS.md).

<p align="center"><img src="research/renders/bending_flower.svg" width="760"></p>

## Exploration: the Flower in higher dimensions, and why E8 does not bend

Build the endless Flower of Life from spheres around the points of a root lattice. From dimension 3 up, its only first-order motions
are the sphere-preserving maps and one slide for each way to cut the lattice into suitable flat layers: 7 in the
3D ball packing, 27 for E6, 28 for E7 and **none for E8**. E8 is the only lattice in the
family whose Flower has no first-order way to bend. A finite piece can still be loose at its edge. See [the page](docs/FLOWER_DIMENSIONS.md).

There are two separate arguments for E8: a short proof by hand, and an exact calculation showing that 243 of its spheres already hold
each other in place. Neither has been reviewed by a mathematician. See [the proofs, and what was known before](docs/E8_RIGID.md).

<p align="center"><img src="research/renders/flower_dimensions.svg" width="760"></p>

## Exploration: figures made of one line

The whole Sri Yantra is one closed line that never crosses itself, and so is the Flower of Life; Metatron's Cube is
not. Also: which musical intervals each grid can play. See [the page](docs/SOUND_AND_LINE.md).

<p align="center"><img src="research/renders/one_line.svg" width="760"></p>

## Exploration: what a model brain draws, and Flowers that swell

Left alone in the dark, a simple model of the visual brain draws stripes or the Flower's six-fold grid, seen as rays,
spirals and dots that grow outward. Real people also draw squares, which it cannot explain. It led to exact
Flowers of Life that swell from ring to ring; the five-petal one is built on the golden ratio. See
[the page](docs/VISION.md).

<p align="center"><img src="research/renders/swelling_flower.svg" width="560"></p>

## Exploration: squares, crosses and the four quarters of the view

People who see patterns in flickering light also draw crosses, diamonds and nested squares, which the usual model of the
visual brain does not explain. In a toy model cut into the four quarters that parts of the real brain use, such figures can
appear if the quarters copy each other mirror-wise. That copying is an assumption; no measurement of it was found. Separately, two favourite
spacings favour squares at √2 and ten-fold stars at the golden ratio, when settings and space allow; stripes and mixtures often win
instead. See [the page](docs/SQUARES.md).

<p align="center"><img src="research/renders/four_quarters.svg" width="640"></p>

## Exploration: the symmetries of the Albert algebra are F₄

The 3 × 3 octonion matrices have a 52-dimensional algebra of symmetries. An exact check of its bracket, not just its dimension,
shows that it is the compact exceptional Lie algebra f₄, a classical theorem. A certificate comes with a separate checker
that shares no code with the program: `python research/check_albert_f4.py`. See [the page](docs/ALBERT_F4.md).

## Additional assurance checks (non-promoting)

The committed historical receipt verification remains authoritative for the
v0.1 kernel. The following independent gates strengthen change detection and
the tested execution boundary, without changing receipt schemas or status:

- `python -m audits.forge_attest --check` compares a versioned SHA-256
  inventory of 42 protected code/data/receipt files with the committed
  `attestations/forge-v0.1-code-data-v1.json` baseline. The inventory is
  **not** a signature or an attestation of the Python/Docker environment.
- `python -m audits.runtime_isolation --image python:3.11-slim-bookworm`
  stages FORGE without LOOM and checks that read-only, non-root and
  no-network container restrictions prevent designated import and I/O
  counterexamples while `smc verify` passes. CI tests 3.11, 3.12 and 3.13.
  This is a *container conformance test*, not a formal isolation proof.

- `python -m audits.strict_v1` closes known gaps in the frozen v0.1 sources
  without editing them: check outcomes must be real booleans, committed receipts
  must stay at O0/HOLD, and kernel imports and file reads follow an allowlist.
  It also provides a firewall check that refuses speculation asserting proof.
- `python -m sacredgeo.records FILE.json` validates site records against
  `data/site_record_schema_v0.1.json`. It checks form, not accuracy.

`smc verify` compares the nine object receipts only. The manifest, the SVG
renders, the published R2 target digests and the exact set of files in
`receipts/` are checked by `python -m unittest tests.test_committed_artifacts`.

See [receipt-producer boundary](docs/RECEIPT_PRODUCER_BOUNDARY.md),
[versioned attestation](docs/FORGE_ATTESTATION_V1.md) and
[runtime boundary](docs/FORGE_RUNTIME_BOUNDARY.md). Independent R2,
a complete environment attestation, and authority elevation remain
**not established**. The governing posture stays **O0 / HOLD**.

## Reference baseline assurance

```
ARCHITECTURE              EVIDENCE-GOVERNED REFERENCE DESIGN
IMPLEMENTATION            PARTIAL (reference kernel v0.1)
FORMAL VERIFICATION       PARTIAL: 7 Lean 4 theorems, CI-checked (φ identities, pentagon
                          ratio, Schläfli classification); geometry over ℝ NOT formalized
REPRODUCTION              R1: 9/9 internal witness, strengthened semantics + mutation-tested
                          R2 (independent party): NOT ESTABLISHED
AUTHORITY                 O0      PRODUCTION  UNESTABLISHED      PROMOTION  HOLD
```

"Exhaustive exact computation" means a finite check, over exact rationals and quadratic
fields, that covers every case of a stated multilinear or algebraic identity. Its trusted
base is this code and CPython. It is **not** a formal proof. Formal proofs are a separate
channel (`lean/`, indexed in `formal/MANIFEST.json`); see below. External theorems (Euclid
XIII.8, Hurwitz 1898, Cartan 1914) are cited, not re-proved. LOOM notes (history,
symbolism) are flagged non-evidentiary, and where a citation hasn't been verified here, it says so.

The original per-object receipts are immutable build evidence. Witness coverage is recorded
separately in `receipts/REPRODUCTION.json`; CI regenerates that report and requires it to
match the committed file exactly.

## Formal proofs (Lean 4) — a parallel evidence channel

`lean/` holds Lean 4 proofs. They use core Lean only, with no Mathlib, and the CI job `lean`
checks them on every push:

| theorem | statement | axioms |
|---|---|---|
| `phi_sq` | φ² = φ + 1 in ℤ[φ] | none |
| `phi_unit` | φ(φ − 1) = 1 | none |
| `phi_pow` | ∀ n, φⁿ⁺¹ = Fₙ + Fₙ₊₁φ (induction) | propext, Quot.sound |
| `twoCos72_minpoly` | 2cos72° = φ − 1 satisfies x² + x − 1 = 0 | none |
| `diag2_eq_phi_sq_side2` | diagonal² = φ²·side² (chord-law values) | none |
| `classification` | p, q ≥ 3 ∧ (p−2)(q−2) < 4 ⟺ {p,q} is one of the five | propext, Classical.choice, Quot.sound |
| `exactly_five` | those five are distinct | none |

CI fails if any theorem's axioms differ from the set recorded in `formal/MANIFEST.json`. That
manifest is bound to the Lean sources by SHA-256, and it states what each theorem does **not**
cover: the trigonometric values, the step from squares to lengths, and the geometric meaning of
the angle condition. The receipts are untouched, so computation and proof remain separate
evidence that agree, and neither replaces the other.

## Layout

```
smc/exact/        L0  Q and quadratic-field towers with exact sign
smc/geometry/     L1–L4  pentagram, vesica, Platonic solids
smc/gematria/     GEC  normalization, systems, adversarial statistics
smc/exceptional/  Cayley–Dickson ladder, derivation algebras
sacredgeo/        Empirical site types, nominal geodesy, singularity guard and record validator
candidate_protocols/  Unratified versioned RNG; not used by v0.1 receipts
research/         Research snapshots and lab code; not used by v0.1 receipts
audits/           Dependency, strict-policy, attestation and container conformance checks
smc/firewall.py   Claim Firewall          smc/receipts.py  L5 canonical receipts
smc/reproduce.py  L6 comparator           smc/render.py    L7 SVG (floats only here)
witness/          independent re-derivations — must not import smc
data/             shared inputs: demo corpus, preregistration, test vectors
receipts/         committed receipts, MANIFEST, REPRODUCTION report
docs/             ARCHITECTURE · RECEIPTS (spec) · CLAIM_FIREWALL · KERNEL_v0.1
```

## Contributing a real reproduction (R2)

The most valuable contribution right now is an **independent witness**: written by someone
else, in any language, from `docs/RECEIPTS.md` and `docs/KERNEL_v0.1.md` alone. Compare its
invariant digests with `receipts/MANIFEST.json` only under the documented
[R2 protocol](docs/R2_REPRODUCTION_PROTOCOL.md). A matching digest is necessary
for agreement but is not proof of independence. Review the implementation,
provenance, execution and precomparison record before accepting an R2 result.

## Governing doctrine

```text
INSPIRATION       != EVIDENCE
DISCOVERY         != PROOF
CONSISTENCY       != TRUTH
FORMAL MODEL      != RUNTIME CONFORMANCE
INTERNAL WITNESS  != INDEPENDENT REPRODUCTION
CRYPTOGRAPHIC HASH != TRUTH
VERIFICATION      != AUTHORITY
```

Intelligence proposes. Mathematics establishes. Evidence substantiates. Governance authorizes.

> Seek the pattern. Prove what can be proved. Test what touches reality.
> Interpret without confusing meaning for evidence. Leave the transcendent open.
