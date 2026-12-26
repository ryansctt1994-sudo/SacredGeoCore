# Receipt-producing dependency boundary — static v0.1 guard

**Status: static integrity gate only.** Issue #29 remains open.

The legacy `smc.kernel.source_digest()` commits the bytes of `smc/**/*.py`
inside each computed v0.1 receipt. It does **not** cryptographically commit
all external runtime code, the Python interpreter, site-packages, or the
separate witness implementation. Existing receipts are frozen and remain
under the original digest convention.

To prevent accidentally importing an unfingerprinted project helper into
a receipt-producing kernel, CI now runs
`python -m unittest tests.test_receipt_boundary -v` as part of
the existing Python 3.11 / 3.12 / 3.13 test matrix.

The static guard scans **every** `smc/**/*.py` source and rejects:

- Python imports outside `smc` and the runtime-reported stdlib;
- internal `smc` module imports that do not resolve to a file or package
  inside the fingerprinted tree;
- direct imports of dynamic loading modules such as `importlib`,
  `runpy`, `pkgutil`, and `site`;
- direct calls to `exec`, `eval`, `compile`, and `__import__`;
- direct `sys.modules`, `sys.meta_path`, and `sys.path_hooks` access;
- unparseable source, repository `.pth`, `sitecustomize.py`,
  or `usercustomize.py` startup hooks;
- unexpected new literal `.json`/`.txt` input filenames in `smc/data.py`.

The three declared v0.1 shared data inputs currently loaded by `smc/data.py`
are `data/demo_corpus_0.txt`, `data/gematria_test_vectors.json`, and
`data/prereg_gec_stats_demo.json`. The guard checks that these files exist
and that the data-loader literal filenames remain exactly this set.
Any change to them still requires the full byte-for-byte receipt checks;
the input filenames alone do not authenticate the bytes.

These tests help prevent unreviewed additions. They **do not establish** a
complete dependency graph or sandbox. Dynamic paths, code generation,
reflection through indirect aliases, native extensions, Python startup code
outside the repository, runtime monkeypatches, subprocesses, data files
read outside the narrow loader, or an environment-compromised runner are
not proven absent. A passing policy check proves only the specified finite
patterns were not found in the inspected checkout.

## Stricter companion check

`python -m audits.strict_v1` adds an allowlist over the same sources. It catches forms this
denylist misses, such as `from sys import modules`, `builtins.exec(...)` and file reads
outside the declared loaders. It is a separate module because `audits/receipt_boundary.py`
is pinned by the v1 attestation. It is still static analysis with the limits above.

## Before expanding the receipt producer

A future receipt implementation that requires a helper outside `smc/`
must not bypass the guard, remove a test, or quietly change the historical
source-digest format. Define a separately versioned manifest including:
the precise code dependency closure, data inputs and exact digests,
interpreter and dependency versions, dynamic-loading policy, and
migration/reference vectors. Accept it only after review and independent
reproduction under the revised protocol.

`candidate_evidence/`, `candidate_protocols/`, and `research/` remain
outside the trusted v0.1 receipt-producing closure and cannot silently
affect a kernel receipt. For research or R2 intake, see their distinct
contracts; no status moves automatically between them.

**No R2, O0 authority, HOLD promotion, production unestablished.**
