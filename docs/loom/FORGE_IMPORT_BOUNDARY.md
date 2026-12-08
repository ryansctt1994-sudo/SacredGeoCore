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

This guard does not claim independent R2 reproduction, does not rewrite
existing receipts, and does not allow any LOOM interpretation to become
FORGE evidence. It addresses only the finite, specified static contract.
