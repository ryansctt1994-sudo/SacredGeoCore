# The Claim Firewall

> **Meaning may motivate inquiry. It cannot manufacture evidence.**

Implemented in `smc/firewall.py`; exercised by the `FW.SELFTEST` receipt.

## Principle

A claim's **type** never changes. Nothing "promotes" a claim. A so-called promotion is
really a *new* claim of another type, and the firewall judges it **only** by evidence
admissible for its own type. Upstream claims of other types count for nothing. A
gematria match can *motivate* a theological reading, but it adds no weight to any
evidentiary claim. And no mathematical truth is admissible as a theological *proof*.

## Types

`MATH` · `COMPUTATIONAL` · `PHYSICAL` · `EMPIRICAL` · `HISTORICAL` · `STATISTICAL` — *evidentiary*
`SYMBOLIC` · `PHILOSOPHICAL` · `THEOLOGICAL` — *interpretive*
`SPECULATIVE` — candidate hypothesis

## Admissible warrant

| claim type | requires (any one row) |
|---|---|
| MATH | proof · formal proof · exhaustive exact computation |
| COMPUTATIONAL | receipt |
| PHYSICAL | physical theory · empirical data |
| EMPIRICAL | empirical data |
| HISTORICAL | primary source · secondary scholarship |
| STATISTICAL | preregistration **and** null model **and** multiple-testing correction |
| SYMBOLIC / PHILOSOPHICAL / THEOLOGICAL | admissible *as interpretation*; rejected if it asserts proof |
| SPECULATIVE | anything, including AI suggestions |

Sampled computation is never a proof. An AI suggestion on its own warrants only `SPECULATIVE`.
If an upstream claim is rejected, every claim derived from it is rejected too.

## Named forbidden promotions (each has a rejecting test case)

| rule | attempted move |
|---|---|
| `GEMATRIA_MATCH ⇏ DIVINE_INTENT` | computational equality → theological proof |
| `GEOMETRIC_SIMILARITY ⇏ CAUSATION` | shape match → physical claim |
| `MATHEMATICAL_BEAUTY ⇏ PHYSICAL_TRUTH` | elegant structure → physical claim |
| `ANCIENT_SYMBOL ⇏ MODERN_MATHEMATICS` | symbol/history → mathematical claim |
| `AI_DISCOVERY ⇏ PROOF` | model output → mathematical claim |
| `MATHEMATICAL_TRUTH ⇏ THEOLOGICAL_PROOF` | theorem → theological proof |

The self-test also checks the permitted moves: a homiletic reading of אחד/אהבה offered
*as interpretation* is accepted, speculation is accepted, and warranted mathematics is accepted.

## FORGE × LOOM in the receipts

FORGE is everything in `checks` and `invariants`. LOOM is the `loom` array. Its entries
are typed (`SYMBOLIC`, `HISTORICAL`, …), carry their provenance, and are always
`evidentiary: false`. Where a LOOM note cites a source the kernel hasn't verified, it says so.
