# SacredGeoCore — Sacred Mathematics Core Reference Kernel v0.1

> **Construct first. Verify second. Interpret third.**
> *Meaning may motivate inquiry. It cannot manufacture evidence.*

This is a computational research kernel with evidence governance built in. It covers exact
geometry, gematria, and exceptional algebra. Every object is built in **exact arithmetic**
(no floats outside rendering), checked by deterministic tests, and recorded as a
**byte-reproducible SHA-256 receipt**. It is then re-derived by a **separate witness
implementation that shares no code** with the kernel. A typed **Claim Firewall** stops
symbolic correspondence from being promoted into proof.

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

* **Gematria coincidences in the demo corpus are *below* chance.** The corpus has 10
  equal-value pairs under the standard system, against 13.1 expected under a letter-shuffle
  null (p ≈ 0.84). Yet 200 two-word phrases from the same 89 words "hit" 26 across the six
  systems. That is the look-elsewhere effect, now measured.
* **The Hurwitz ladder falls out exactly.** Each step loses one property (commutativity,
  then associativity, then alternativity and the norm). The derivation algebra of O has
  dimension 14, computed as the exact nullity of a 512×64 linear system over Q.

<p align="center"><img src="renders/pentagram.svg" width="360"> <img src="renders/vesica.svg" width="420"></p>

## Status — honest

```
ARCHITECTURE              STRONG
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
smc/firewall.py   Claim Firewall          smc/receipts.py  L5 canonical receipts
smc/reproduce.py  L6 comparator           smc/render.py    L7 SVG (floats only here)
witness/          independent re-derivations — must not import smc
data/             shared inputs: demo corpus, preregistration, test vectors
receipts/         committed receipts, MANIFEST, REPRODUCTION report
docs/             ARCHITECTURE · RECEIPTS (spec) · CLAIM_FIREWALL · KERNEL_v0.1
```

## Contributing a real reproduction (R2)

The most valuable contribution right now is an **independent witness**: written by someone
else, in any language, from `docs/RECEIPTS.md` and `docs/KERNEL_v0.1.md` alone. If its
invariant digests match the ones in `receipts/MANIFEST.json`, that is the first R2 result.

> Seek the pattern. Prove what can be proved. Test what touches reality.
> Interpret without confusing meaning for evidence. Leave the transcendent open.
