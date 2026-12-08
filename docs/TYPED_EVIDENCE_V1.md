# Typed invariant encoding v1 — candidate, not ratified

Status: **DRAFT / NON-PROMOTING**. Issue #22. The Python package is `candidate_evidence/`, not R2. The unratified codec is outside `smc/` and is not called by the receipt builder. The legacy source fingerprint is not a security seal on this research module; it must not be used to attest future evidence without a separately approved code-and-data manifest. This is a new byte format for
future evidence, **not** a replacement for v0.1 receipt verification.

## Problem

The existing v0.1 canonicalizer turns Python Fraction(1, 2) into the JSON
string "1/2". It gives that rational and literal string the same canonical
bytes. This is an **encoding collision**, not a SHA-256 collision. A v0.1
invariant digest cannot prove the original value was a rational.

## Proposed v1 encoding

Each value has an explicit type tag:

| Type | Wire node |
| --- | --- |
| null | {"t":"null"} |
| boolean | {"t":"bool","v":true} |
| integer | {"t":"int","v":"-12"} |
| text | {"t":"str","v":"1/2"} |
| reduced rational | {"t":"rat","n":"1","d":"2"} |
| list | {"t":"list","items":[...]} |
| map | {"t":"map","entries":[["key", {...}], ...]} |

Integer text must be canonical decimal; rational numerator and positive
denominator must be coprime. Maps have string keys, unique and sorted
lexicographically. Floats, tuples, custom classes, duplicate JSON object
keys, NaN/Infinity, extra fields and ambiguous numeric representations
are rejected. Arbitrary string values are **never** guessed to be rationals.

The envelope has four required fields and no others:

```json
{
  "encoding": "smc-typed-invariants/1",
  "object_id": "SYNTHETIC.ONE",
  "schema_id": "schema/synthetic/1",
  "value": {"t":"rat","n":"1","d":"2"}
}
```

Hash definition:

```text
SHA256(
  b"SMC\x00R2\x00typed-invariants\x00v1\x00"
  + UTF8(JSON(envelope, sorted_keys=True, compact_separators, ensure_ascii=False))
)
```

The object ID and schema ID are inside the hash commitment, so using the same
value for different objects or schemas does not imply digest equality.
The domain prefix separates typed evidence hashes from legacy receipt hashes.

## Frozen synthetic vectors

For object_id SYNTHETIC.ONE and schema_id schema/synthetic/1:

| Typed value | New digest |
| --- | --- |
| Fraction(1, 2) / rat(1,2) | `3f53c6731b12433f57d5bf6f60959910b9726c04fbd39f5c6eb48f08a10125e3` |
| literal string "1/2" | `6f2a6e87e9d5d2a807a7901deea2753314f715205803b03e033212466589ff2f` |

These are encoding regression vectors, **not independently reproduced
scientific results**. Run `python -m unittest tests.test_typed_evidence -v`
and compare on each supported Python runtime.

## Migration and acceptance gates

1. Freeze a reviewed, **object-specific typed invariant schema** for every R2
   target. The caller-supplied schema_id in this candidate module is only an
   identifier, not an independently validated schema. Its presence does not
   certify schema compliance.
2. Independently audit every legacy invariant field against the public object
   specification and original derivation. A legacy string like "1/2" cannot
   automatically be promoted to a rational. Record unresolved ambiguities.
3. Generate a separate, versioned trusted target manifest using those reviewed
   typed schemas. Do not overwrite or reinterpret any existing v0.1
   MANIFEST.json, receipt, invariant digest or historical R1 result.
4. Add packet intake and reviewer verification for this separate typed
   manifest; reject cross-version digest comparisons. The existing R2 intake
   PR #8 remains a **v0.1 legacy-wire validator** until this separate
   integration is reviewed.
5. Require independent cross-runtime vectors and adversarial fixtures before
   accepting the v1 schema or any migrated target digest.

This candidate explicitly does **not** complete those migration steps and
does not establish R2 independence. It leaves authority at O0, promotion at
HOLD, and production unestablished.
