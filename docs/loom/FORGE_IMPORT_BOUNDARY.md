# FORGE static dependency-closure guard (candidate)

Status: **STATIC ASSURANCE ONLY / O0 / HOLD**. Issue #13.

Run from the repository root:

```sh
python -m audits.forge_depguard
python -m unittest tests.test_forge_depguard -v
```

The existing kernel test discovery also exercises this guard through
`test_actual_forge_dependency_closure` on all supported Python versions.

## Audited contract

The guard parses source ASTs in `smc/` and `witness/` and visits
all statically imported first-party Python modules reachable from them.
It handles absolute and relative imports, imported aliases, and chains
through first-party helper modules. Fail-closed checks reject:

- direct or transitive references to modules with `research` / `loom` path segments;
- literal LOOM/research module and file-path references;
- common dynamic import/execute entrypoints, including aliases for
  `importlib.import_module`, `importlib.util.spec_from_file_location`,
  `runpy.run_module`, and `exec` / `eval` / `compile`;
- direct imports of unreviewed non-stdlib, non-first-party modules;
- invalid relative imports and Python files that fail parsing.

Adversarial fixtures include direct, relative, alias, transitive,
dynamic, literal path, third-party and benign negative controls.
Additional negative fixtures reject assignments such as `loader =
importlib.import_module`, reflection through `getattr(importlib, ...)`,
arbitrary `sys.modules` access (except the witness's exact negative
`sys.modules['smc'] = None` import sentinel), entry-point discovery,
and checked-in interpreter startup hooks (`.pth`, `sitecustomize.py`, `usercustomize.py`).
These are only finite recognized patterns, not an exhaustive Python
execution-capability proof.

## Limits and runtime boundary

**A green result is not a runtime noninterference proof.** Python
reflection, constructed import names, calls through indirect aliases,
plugin discovery, monkeypatching, source generation, native extensions,
file I/O via computed paths, subprocesses, and runtime path modifications
are not fully proven absent by AST inspection.

The proposed acceptance boundary for any *operational* use must be a
separate constrained execution process, with no LOOM/research directory
mount, no ability to load unreviewed third-party plugins, controlled
inputs/outputs, and explicit resource and network policy. Do not use
this static checker as a security sandbox or authority mechanism.

## Executable container conformance — candidate

The additional `forge-runtime-isolation.yml` workflow runs on Linux with
Python 3.11, 3.12 and 3.13. It stages **only** the FORGE Python sources
(`smc/`, `witness/`), the three declared data inputs, the nine receipts
plus manifest/reproduction report, and an audit probe. In particular, the
host repository's `research/`, `candidate_protocols/`, `candidate_evidence/`,
and .git tree are not mounted in the container.

The staging script `audits/runtime_isolation.py` refuses symlinks and
unrecognized Docker image names and has **no unsandboxed fallback**. Docker
runs as a non-root user, with a read-only root and bind mount, no network,
no additional Linux capabilities, a no-new-privileges setting, limited
memory/CPUs/PIDs, and Python `-I -S -B`. The probe attempts ordinary,
aliased, reflected, and dynamically generated LOOM imports, literal LOOM
file access, a write to the staged root, and an outbound network connect;
all must fail before a full `smc verify` pass.

Run explicitly on a Docker-enabled Linux host:

```shell
python -m unittest tests.test_runtime_isolation_stage -v
python -m audits.runtime_isolation --image python:3.11-slim-bookworm
```

**Security and provenance limits:** This confirms the specified mount and
container restrictions in the tested environment. It is not a formal
noninterference proof, a defense against Docker daemon/host compromise,
a general-purpose sandbox for untrusted native code, or a guarantee about
unreviewed Python image content. Images are selected from a short allowlist
but currently use mutable tags rather than pinned image digests. A host-level
attestation, pinned image digest, immutable provenance, full receipt-producer
dependency closure and independent reproducibility are still needed before
a stronger security or evidentiary claim.

This guard does not claim independent R2 reproduction, does not rewrite
existing receipts, and does not allow any LOOM interpretation to become
FORGE evidence. It addresses only the finite, specified static contract.
