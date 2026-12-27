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

## Reason codes (normative)

Every verdict carries a set of stable reason codes. `FW.SELFTEST` records them in its
invariants, so a witness or an R2 reproducer has to reproduce **why** a claim was rejected,
not just **whether** it was. A claim is accepted if and only if its code set is empty.

| code | fires when |
|---|---|
| `AI_ONLY` | the evidence kinds are exactly `{ai_suggestion}` and the type is not `SPECULATIVE` |
| `INSUFFICIENT_WARRANT:<TYPE>` | the type is evidentiary and no admissible evidence set is fully covered |
| `INTERPRETIVE_ASSERTS_PROOF:<TYPE>` | the type is interpretive and `asserts_proof` is true |
| `FORBIDDEN:<label>` | at least one of the two codes above fired, the named rule's target equals the claim's type, and some **direct** upstream claim's type is in the rule's source set |
| `UPSTREAM_REJECTED:<id>` | a **direct** upstream claim `<id>` is itself rejected. Rejection therefore propagates transitively, one link at a time. |

The case graph is data, not code: `data/firewall_cases.json` lists claims (type, evidence
kinds, `derived_from`, `asserts_proof`) and twelve cases. These are the six named
promotions, three permitted moves, direct poisoning (`p1`, which has sufficient evidence of its
own but is built on a rejected claim), transitive poisoning (`p2`), and a control showing that an
accepted upstream claim does not poison anything (`p3`).

## Known limitation: two rules cannot be told apart

`GEOMETRIC_SIMILARITY ⇏ CAUSATION` and `MATHEMATICAL_BEAUTY ⇏ PHYSICAL_TRUTH` are both
MATH → PHYSICAL at the type level. Any MATH-derived PHYSICAL claim without physical
warrant fires **both** codes (cases `t2` and `t3`). The firewall still rejects correctly, but
it cannot say *which* fallacy was committed, because "similarity" and "beauty" are not
claim types. Separating them would need finer typing of the upstream claim, such as a
`relation: similarity | aesthetic` tag. That is a design decision, recorded here and not yet made.

## FORGE × LOOM in the receipts

FORGE is everything in `checks` and `invariants`. LOOM is the `loom` array. Its entries
are typed (`SYMBOLIC`, `HISTORICAL`, …), carry their provenance, and are always
`evidentiary: false`. Where a LOOM note cites a source the kernel hasn't verified, it says so.
