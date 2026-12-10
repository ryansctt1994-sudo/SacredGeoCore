# R2 Independent Reproduction Protocol

Status: **OPEN — R2 NOT ESTABLISHED**

This protocol defines what Sacred Mathematics Core will accept as independent
reproduction of the Reference Kernel v0.1 results.

## Goal

R2 is not another internal implementation. It requires a **separate person or team**
to obtain the same implementation-independent invariants from the public specification
without importing, copying, or calling the primary `smc/` implementation or the internal
`witness/` implementation.

Partial R2 is recorded per object. Global R2 requires all nine v0.1 objects to pass.

## Permitted inputs

An external reproducer may use:

- `docs/RECEIPTS.md`
- `docs/KERNEL_v0.1.md`
- `docs/CLAIM_FIREWALL.md`
- public mathematical literature cited by those documents
- `data/` inputs where the object definition explicitly depends on them
- the public object identifiers and receipt/invariant schema
- any programming language, CAS, theorem prover, or exact-arithmetic library, provided all dependencies are disclosed

The reproducer may inspect the committed target digests when comparing results, but should
commit or timestamp their implementation and generated invariant values **before** recording
the final comparison result.

## Independence requirements

The R2 implementation must not:

- import or execute code from `smc/`
- import or execute code from `witness/`
- copy implementation functions from either directory
- shell out to `python -m smc ...` or `python -m witness`
- treat the expected digest itself as the computed result
- replace a mathematical computation with a hard-coded expected invariant

Using the same published mathematical definitions is expected. Reusing implementation code is not.

## Required output

For every reproduced object, emit a JSON record:

```json
{
  "object_id": "SGC.PENTAGRAM.PHI",
  "reproducer": {
    "name_or_handle": "...",
    "implementation_repo": "...",
    "commit": "...",
    "language": "...",
    "runtime": "...",
    "dependencies": []
  },
  "invariants": {},
  "invariants_digest": "...",
  "self_checks_passed": true,
  "comparison": "AGREE"
}
```

`invariants` must use the canonicalization rules in `docs/RECEIPTS.md`.

## v0.1 target invariant digests

| object | invariant digest |
|---|---|
| `SGC.PENTAGRAM.PHI` | `ee33dc4f495ff3c1ec4447e3f3be2177ec1077863f9277caf5cf1a84893e346f` |
| `SGC.VESICA` | `deb850bcca0f97e888d2489bdfdc3805fe32b41d0ecbfff01ec8d504c6bc6ef7` |
| `SGC.PLATONIC` | `be3dde297a061780fa864bc7c87b899d0139da0f82823ea564c5516e52cff95d` |
| `GEC.HEBREW.SYSTEMS` | `af60015c6a83a978b4bfa1fb3b1c8dc013bd7e7f373c3e69c12d62ede3691cc0` |
| `GEC.STATS.DEMO` | `8f8feb6d2290df91b21130822602ca02409fcaf53e6dcc470e0ec05abb23482f` |
| `EXM.HURWITZ_LADDER` | `73090ff810f0e15ea6fcc55e5b72ffd75b30a0163efac3defc15b62639211cb6` |
| `EXM.DERIVATIONS` | `63051131ea48e98d4d5f532e2e61e2f61e982cf6e2d796ccc5b225e8f3fc912a` |
| `EXM.DERIVATIONS.SEDENION` | `b187d0af5c23cad5cdd1fdc56883580e863012286e53f7ef0bfda2dcf387b6e3` |
| `FW.SELFTEST` | `74167860d4e9633eefb384d0dd794f88552892ccb1bd797029ad104323d3012b` |

## Object-specific minimums

### Geometry

The independent implementation must derive the invariants rather than copying coordinates
from the committed receipt. Equivalent exact coordinate choices and scaling conventions are
allowed if they are normalized into the specified invariant representation.

### Gematria systems

The reproducer must independently implement the six named systems and the documented Hebrew
normalization profile. Shared public Unicode definitions are allowed.

### Statistics demo

The reproducer must use the committed demo corpus and preregistration, replay the stated seeded
protocol, and reproduce the exact invariant record. Agreement here validates the implementation
and protocol only; it does **not** promote the unprovenanced demo corpus into historical evidence.

### Exceptional mathematics

The reproducer should use an implementation-diverse representation where practical. A different
Cayley-Dickson convention is acceptable if normalization produces the same specified invariants.

### Claim Firewall

The reproducer must implement the policy and reason-code semantics in `docs/CLAIM_FIREWALL.md`
independently. It must evaluate the claim graph in `data/firewall_cases.json` and reproduce, for
all 15 claims, both the verdict and the exact set of reason codes. Hard-coding the expected
true/false vector, or the expected code sets, is not an R2 reproduction.

## Acceptance states

For each object:

- **R2-AGREE** — independent implementation, self-checks pass, invariant digest matches
- **R2-DISAGREE** — independent implementation completes but invariant digest differs
- **R2-INCOMPLETE** — implementation does not yet cover the full invariant
- **R2-INVALID** — independence requirements were not met

A disagreement is evidence, not a failure to be hidden. It should open an investigation into
spec ambiguity, implementation defects, convention mismatches, or a primary-kernel error.

## Required attestation

The reproducer should include:

1. identity or stable public handle;
2. repository URL and immutable commit identifier;
3. implementation language/runtime and dependency versions;
4. operating system and architecture;
5. exact command(s) used;
6. generated invariant records;
7. comparison results;
8. a statement that `smc/` and `witness/` code was not imported, executed, or copied;
9. any ambiguities or deviations encountered.

## Promotion rule

No maintainer may label the project globally **R2** from an internal implementation.

Global R2 becomes eligible only when an external reproduction packet covers all nine objects
and every object is R2-AGREE. Until then:

```
R1 = ESTABLISHED INTERNALLY
R2 = NOT ESTABLISHED
AUTHORITY = O0
PROMOTION = HOLD
```

Independent reproduction increases confidence in the computational results. It does not turn
symbolic, philosophical, historical, theological, or physical interpretations into evidence.
