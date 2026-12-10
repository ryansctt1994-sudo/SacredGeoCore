# Receipt & Canonicalization Specification — `smc-receipt/0.1`

This is the contract shared by the primary kernel (`smc/`) and every witness
(`witness/`). Witnesses implement it from this text; they never import `smc`.

## Canonical JSON

A value is canonicalized to bytes by:

1. **Exact values only.** Floats are forbidden anywhere in evidence (`FloatInEvidence`).
2. **Rationals** serialize as strings: `"p/q"` in lowest terms with `q > 0`, or `"p"` when `q = 1`.
3. **Elements of Q(√d)** serialize as `{"rational": "<p/q>", "sqrt<d>": "<p/q>"}`, which means p + q·√d.
   Deeper tower elements must first be *descended* into Q(√d) (an error is raised if they don't lie there).
4. Keys sorted, separators `,` and `:` with no whitespace, UTF-8, non-ASCII emitted literally.
5. Digest = SHA-256 over those bytes, hex-encoded.

Files on disk are pretty-printed for people to read. Hashes are always computed over the canonical bytes.

## Receipt fields

| field | meaning |
|---|---|
| `object_id` | stable identifier, e.g. `SGC.PENTAGRAM.PHI` |
| `claim` | typed claim record + the firewall verdict (see CLAIM_FIREWALL.md) |
| `implementation` | name, version, supported runtime (not the running interpreter), SHA-256 of all kernel sources |
| `spec` | construction parameters: what was built, and how |
| `checks` | list of `{id, passed, detail?}`; `status` is PASS only if every check passed |
| `invariants` | **implementation-independent** results, the only thing witnesses must reproduce |
| `invariants_digest` | SHA-256 of `invariants` |
| `loom` | interpretive notes. Always `evidentiary: false`. Never read by any check. |
| `notes` | caveats, e.g. quantities recorded but not certified |
| `governance` | `authority O0`, `promotion HOLD`, `production UNESTABLISHED` |
| `receipt_digest` | SHA-256 of every other field |

## Determinism

Receipts contain no timestamps, hostnames or randomness that isn't seeded. Running
`python -m smc verify` rebuilds every receipt and requires **byte identity** with the
committed files. A receipt changes exactly when its code, spec or results change, and never with the
CPython version: CI enforces byte identity on 3.11, 3.12 and 3.13.

The object receipts are immutable evidence of the primary build. Witness status is recorded
separately in `receipts/REPRODUCTION.json`. CI regenerates that report and requires the
committed report to match exactly.

## Reproduction levels

| level | meaning | status |
|---|---|---|
| R0 | single implementation | — |
| R1 | implementation-diverse witness in the same project | **achieved for 9 of 9 objects** (strengthened: reasons/structure, mutation-tested) |
| R2 | independent reproduction by a separate party | **NOT ESTABLISHED** |

A witness emits `{object_id: {invariants, invariants_digest, self_checks_passed}}`. The
comparator returns `AGREE`, `DISAGREE`, `UNWITNESSED` or `WITNESS_SELF_CHECK_FAILED`.

For R2 acceptance criteria and the required external attestation, see
`docs/R2_REPRODUCTION_PROTOCOL.md`.
