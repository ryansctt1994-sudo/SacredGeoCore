# LOOM Layer — Interpretive Research

Status: **CANDIDATE_UNRATIFIED · NON-EVIDENTIARY**

This directory contains symbolic, philosophical, theological, and speculative interpretations
that may be informed by FORGE objects in SacredGeoCore.

## One-way firewall

```
FORGE result -> may inform -> LOOM interpretation
LOOM interpretation -X-> FORGE evidence / proof / authority
```

LOOM claims may reference stable FORGE object identifiers such as
`SGC.PENTAGRAM.PHI` or `GEC.HEBREW.SYSTEMS`. They do not alter those objects,
their receipts, their invariant digests, or their evidentiary status.

A LOOM entry is never admissible by itself as:

- mathematical proof;
- physical or empirical evidence;
- historical provenance;
- statistical evidence;
- operational authority;
- theological proof.

If an interpretation motivates a testable proposition, create a new BRIDGE/LAB claim with its
own admissible evidence. Do not "promote" the LOOM claim.

## Current machine-readable register

See `research/bridge/claims.json`.

The register begins only with interpretations tied to already-witnessed v0.1 FORGE objects.
Historical items such as Metatron/Shaddai 314, Flower-of-Life provenance, Sri Yantra
construction history, Tree-of-Life reception history, and monument-ratio claims are intentionally
not asserted here until source-bearing research objects exist.

## Research metadata contract (candidate v0.1)

Issue #18 is addressed in part by the sidecar `research/claim_metadata.json`.
It covers the five interpretive claims, four historical records and two
synthetic result snapshots currently in the inventory. Every record must
carry assumptions, method, negative controls, uncertainty, evidence ceiling,
and reproduction status, linked by its stable ID and exact source path.
Explicit UNKNOWN or NOT_APPLICABLE descriptions are allowed where justified;
a populated field does not certify that a source or result is correct.

Run from the repository root:

```sh
python -m research.validate_claim_metadata
python -m unittest tests.test_claim_metadata -v
```

The validator rejects missing, duplicate, orphaned or malformed records,
inconsistent source/kind, and unsupported evidence or reproduction promotion.
The policy is intentionally scoped to the current LOOM inventory: it is not
yet a portfolio-wide CMA schema, a full source audit, or an inline migration.
The original claim records and experimental snapshots remain unchanged.
New records in the scanned directories must have sidecar metadata.
Changes to existing record contents still require human review; the sidecar
does not cryptographically bind source content.

## Governing maxim

> Meaning may motivate inquiry. It cannot manufacture evidence.
