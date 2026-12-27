# Sacred Mathematics Core × Sacred Geometry Core — Architecture Baseline

*Baseline: 2026-11-29 · Umbrella: Weaver Nexus Systems — Evidence-Governed Computational Mathematics*

> **Construct first. Verify second. Interpret third.**

## Identity

SMC is a computational research architecture with evidence governance built in. It covers
exact geometry, number systems, symmetry, exceptional mathematics, historical sacred
mathematics, and how people have interpreted them. Its central design goal is to stop
symbolic correspondence from ever being promoted into mathematical, physical or
metaphysical proof. It keeps these questions apart: *what is mathematically true · what
has been computed and reproduced · what occurs in physical theory · what was historically
believed · what is statistically unusual · what is symbolically meaningful · what remains
interpretation.*

## Domain map

```
                         SACRED MATHEMATICS CORE
        ┌───────────────────────┼────────────────────────┐
  SACRED GEOMETRY CORE    SACRED NUMBER CORE     EXCEPTIONAL MATHEMATICS
  φ/pentagram, Vesica,    φ, Fibonacci, sequences R, C, H, O; G₂; Spin(8)
  Platonic, Penrose, ...  modular structure       triality; F₄…E₈; H₃(O); OP²
        └──────────┬────────────┴─────────────┬──────────┘
         GEMATRIA & ENCODING CORE      MATHEMATICAL PHYSICS
         normalization, named systems  (no claims made in v0.1)
         provenance, adversarial stats
                   └──────────────┬──────────────┘
                            CLAIM FIREWALL
                     FORGE ──────────────── LOOM
              proof/computation        history/symbolism
              verification/reproduction philosophy/theology
                            HUMAN JUDGMENT
```

## Layer hierarchy (SGC)

| layer | role | v0.1 implementation |
|---|---|---|
| L0 Exact algebra | Q and towers of real quadratic fields, with exact sign | `smc/exact/field.py` |
| L1 Primitives | points, dot/cross, line intersection | `smc/geometry/primitives.py` |
| L2 Construction | pentagram, Vesica, five solids, Cayley–Dickson | `smc/geometry/*`, `smc/exceptional/*` |
| L3 Symmetry | 72° rotation, duality, derivation algebras | inside the objects' checks |
| L4 Verification | deterministic checks, exhaustive multilinear tests | every `verify()` |
| L5 Receipts | canonical JSON + SHA-256 | `smc/receipts.py`, `docs/RECEIPTS.md` |
| L6 Reproduction | implementation-diverse witness, comparator | `witness/`, `smc/reproduce.py` |
| L7 Rendering | SVG; the only layer allowed floats | `smc/render.py` |
| L8 Interpretation | LOOM notes, non-evidentiary | `loom` field of receipts |

AI sits alongside these layers, not inside them: **AI proposes; deterministic verification decides.**

## Two kinds of "specialness"

* **Culturally selected:** humans → symbols → meaning. Gematria mostly lives here.
* **Mathematically forced:** axioms → classification → exceptional structures. Hurwitz's 1, 2, 4, 8 lives here.
* **Physically used:** structures → models of nature (Reality has veto).
* **Theologically asked:** *why is there intelligible order at all?*

These questions are related, but none of them answers another automatically.

## Maturity (after Reference Kernel v0.1)

| component | architecture | implementation | evidence |
|---|---|---|---|
| Exact algebra (L0) | strong | **v0.1 implemented** | exact, tested |
| Classical geometry | strong | **3 objects implemented** | exhaustive exact checks + R1 witness |
| Receipts (L5) | strong | **canonical format implemented** | byte-deterministic |
| Gematria Core | defined | **6 named systems + normalization** | R1 witness |
| Gematria statistics | strong | **null models, BH/Bonferroni, look-elsewhere** | demo corpus only |
| Exceptional mathematics | strong map | **CD ladder, Fano, Der dims** | exhaustive exact; G₂ *group* not verified |
| Lean / formal verification | roadmap | none for the kernel; one research theorem, [the endless E8 Flower cannot bend](E8_RIGID.md#what-lean-has-checked) | NOT ESTABLISHED for the kernel |
| Independent reproduction | defined | R1 only | **R2 NOT ESTABLISHED** |
| Theology / metaphysics | rich | LOOM notes | interpretive, never evidentiary |

**ARCHITECTURE: STRONG · IMPLEMENTATION: PARTIAL · R2 REPRODUCTION: NOT ESTABLISHED · AUTHORITY: O0 · PROMOTION: HOLD**
