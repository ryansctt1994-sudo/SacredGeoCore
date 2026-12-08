# FORGE-only container conformance on main

Status: **tested operational separation check — not a noninterference proof**.
Tracks issue #13 and complements the static source closure and SHA-256
inventory in issue #29.

CI stages only `smc/**/*.py`, `witness/**/*.py`, three current v0.1
input files, the nine historical receipt objects, MANIFEST/REPRODUCTION
reports and a fixed runtime probe. It refuses symlinked staged inputs.
No directory named `research`, `candidate_evidence`,
`candidate_protocols`, or `loom` is included. Python and Docker can
see the stage only through a read-only bind mount.

In a Docker-enabled Linux runner, each Python 3.11–3.13 image is
launched as non-root, with no network, read-only root, zero additional
Linux capabilities, no-new-privileges, capped memory/CPU/PIDs, a
temporary scratch mount and Python interpreter flags `-I -S -B`.

The runtime probe checks that ordinary, constructed, reflected and
executed LOOM imports all fail; host research files cannot be read,
the staged root cannot be written, outbound connections are denied,
and `smc verify` still regenerates all historical receipts.

```sh
python -m unittest tests.test_runtime_isolation_stage -v
python -m audits.runtime_isolation --image python:3.11-slim-bookworm
```

**Limitations:** Docker, the Linux host, the Python image, and
interpreter/stdlib are trusted. Image tags are allowlisted but not
pinned to immutable OCI digests, and the code/data attestation separately
does not include these runtime dependencies. This is not a safe sandbox
for arbitrary hostile native code, a comprehensive information-flow
proof, independent R2 evidence, or promotion authority. A passing
container check cannot authorize LOOM-to-FORGE promotion.

The workflow fails if Docker is absent; it does not fall back to
unisolated execution. FORGE's historical v0.1 receipt algorithm and
receipts remain byte-for-byte unchanged.

**NO SILENT BRIDGE · NO SILENT PROMOTION · NO SILENT RESTORATION · NO THRONE**
