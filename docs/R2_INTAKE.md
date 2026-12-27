# R2 evidence intake v0.1

This is a mechanical intake check for the external reproduction process in
[R2_REPRODUCTION_PROTOCOL.md](R2_REPRODUCTION_PROTOCOL.md), not an independent
witness or an acceptance decision. It addresses issue #3.

## Submission format

An external reproducer can wrap one or more protocol records in a packet:

```json
{
  "packet_version": "smc-r2-packet/0.1",
  "attestation": {
    "os": "OS and version",
    "architecture": "CPU architecture",
    "precomparison_ref": "immutable commit or timestamped artifact reference",
    "independence_statement": "Describe how the implementation was developed without importing, executing or copying smc/ or witness/ code.",
    "commands": ["exact command used"],
    "ambiguities": []
  },
  "records": [
    {
      "object_id": "SGC.VESICA",
      "reproducer": {
        "name_or_handle": "external-reproducer",
        "implementation_repo": "https://example.org/independent-implementation",
        "commit": "REPLACE_WITH_FULL_GIT_COMMIT_HASH",
        "language": "implementation language",
        "runtime": "runtime and version",
        "dependencies": []
      },
      "invariants": {},
      "invariants_digest": "REPLACE_WITH_COMPUTED_SHA256",
      "self_checks_passed": true,
      "comparison": "AGREE"
    }
  ]
}
```

The example is deliberately incomplete and is not evidence. Replace placeholders
with actual independently computed records. Use one packet per reproducer and
environment. Dependencies are strings with versions (or an empty list); commands
must be nonempty; ambiguities/deviations may be an empty list. The v0.1 intake
requires full lowercase Git object IDs (40 or 64 hexadecimal characters) for
implementation commits. Other immutable revision schemes need manual handling.
The precomparison reference can be a commit or timestamped artifact reference.
Submit only completed invariant computations; omit unfinished objects and describe
them separately in the submission. The comparison is AGREE or DISAGREE.

## Run

From a trusted checkout of the kernel version being reproduced:

```sh
python r2_intake.py /path/to/packet.json > intake-report.json
python -m unittest tests.test_r2_intake -v
```

The CLI reads the checkout's committed receipts/MANIFEST.json, never a target
supplied by the submitter. Record the checkout's immutable Git commit when
publishing an intake report. The report also binds canonical SHA-256 digests of
the manifest and complete packet, lists every target, and contains its own digest
computed before adding the report_digest field. No kernel receipts are rewritten.

## Mechanical checks

| Status | Meaning |
| --- | --- |
| DIGEST_MATCH | Recomputed invariant digest matches target and declaration; submitted self-check flag is true and comparison agrees. |
| DIGEST_MISMATCH | Recomputed digest agrees with declaration but differs from target. |
| SELF_CHECK_FAILED | Submitted self-check flag is false, with a consistent declared digest. |
| INVALID | Record is malformed, its digest is forged/inconsistent, or a matching record claims DISAGREE. |
| MISSING | Target was omitted; no assertion about its reproduction. |

Duplicate JSON keys, floats, NaN/Infinity, duplicate or unknown object IDs and
missing packet attestation are rejected. Mismatched records retain both the
declared and computed digests and whether the submitter's comparison is consistent.

Exit code 0 means at least one digest match with no invalid, mismatched or
failed records. Partial coverage may therefore exit 0. Exit code 1 means
record-level problems or no matches. Exit code 2 means input or packet-level
failure; diagnostic output is written to stderr rather than a JSON report.

## Encoding boundary and known limitation

Programmatic callers must supply the same plain JSON types accepted by the CLI:
objects with string keys, arrays, strings, integers, booleans and null.
Fractions, tuples, floats and custom Python objects are rejected before hashing.

The legacy v0.1 receipt canonicalizer represents a rational as an ordinary
string (e.g. Fraction(1,2) and "1/2" have identical canonical bytes). This is
an encoding collision, not a SHA-256 collision. Intake checks the legacy wire
representation only: DIGEST_MATCH does not establish typed semantic equality.
The interpretation of a field still depends on its versioned object specification.
No existing receipt digest is changed by this intake guard.

A future version should introduce explicit typed invariant schemas and a new,
domain-separated canonical encoding, with migration vectors and independent
review. Do not compare such digests directly with v0.1 digests or silently
reinterpret existing string values as rationals.

## Human acceptance gate

Even all_target_digests_match=true cannot establish independence. A submitter
could copy the committed invariants or falsely attest to self-checks. The tool
checks neither identity, repository contents, signatures, execution, chronology,
nor the truth of attestation statements. It never runs submitted code or fetches
external URLs. Reviewers must verify the evidence provenance and independence,
re-run the implementation in a suitable isolated environment, and apply the
published protocol before classifying an object as R2-AGREE, R2-DISAGREE,
R2-INCOMPLETE or R2-INVALID.

The report always leaves independence NOT VERIFIED, R2 NOT ESTABLISHED BY THIS
REPORT, authority O0, promotion HOLD, and production UNESTABLISHED. It cannot
promote mathematical results into historical, empirical, or theological claims.

The tests deliberately use synthetic records, including a copied committed
receipt. They test the intake mechanism only and must never be counted as R2.
