# FORGE v0.1 code/data attestation — separate audit record

**Status: candidate SHA-256 inventory; not a new v0.1 receipt, independent
reproduction, runtime image attestation, or promotion.** Issues #29 and #13.

The proposed `attestations/forge-v0.1-code-data-v1.json` commits a
path-specific SHA-256 digest and byte count for each:

- `smc/**/*.py` and `witness/**/*.py` source file;
- the three explicit legacy receipt inputs: demo corpus, gematria vectors and
  the preregistered GEC statistics model;
- the nine committed object receipts, `receipts/MANIFEST.json`,
  and `receipts/REPRODUCTION.json`;
- the policy-check implementations `audits/receipt_boundary.py` and
  `audits/forge_attest.py`.

It also records the schema version, O0/HOLD/R1 constraints and explicit
`runtime: NOT_ATTESTED`. A manifest digest is SHA-256 over a
domain-separated compact canonical JSON serialization with sorted keys;
the domain prefix is `SGC-FORGE-CODE-DATA-ATTEST-v1\x00`.

The audit code runs with stdlib only, rejects symlinked source files and
parent directories and fails on missing, altered or additional protected
Python files. The committed manifest is always **checked**, never rewritten
by the CI validator. The separate authoring command
`python -m audits.forge_attest --emit` generates a proposed manifest for
human and independent review; it is not used to auto-repair an integrity
mismatch. CI runs `python -m audits.forge_attest --check` on Python
3.11, 3.12 and 3.13, and the ordinary test suite exercises tampering
and restoration-negative controls.

## Evidence and threat boundaries

The historical nine object receipt bytes and their v0.1
`smc.kernel.source_digest()` scheme are untouched. This **additional**
inventory does not silently rehash old evidence or claim a new mathematical
proof. The manifest is versioned and exists alongside the historical
references, not inside them.

The manifest is not a signed attestation: a writer able to alter both code
and the checked-in manifest can forge a matching pair. Its own generator and
CI configuration require trusted review. It does not fingerprint Python or
Docker binaries, operating-system libraries, the GitHub Actions runner,
transitive stdlib/native dependencies, or the full interpreter startup
environment. It does not prove dynamic-import noninterference. Cross-runtime
agreement on these checks does not establish independent R2. Combining this
hash inventory with the container conformance PR #32 adds two complementary
assurance checks; it does not make their limitations disappear.

A future expanded receipt producer must use a new schema/manifest and
separately reviewed data and code closure, not a quiet change to this
historical v1 record. The research and interpretation layer remains
outside this record and cannot silently acquire evidentiary authority.

**NO SILENT BRIDGE · NO SILENT PROMOTION · NO SILENT RESTORATION · NO THRONE**
