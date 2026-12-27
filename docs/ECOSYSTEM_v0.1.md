# External Research Ecosystem v0.1 — Phase I–II

Additive, zero-runtime-dependency staging package for Python 3.11+. All seven source references are candidate immutable pins resolved in the prior GitHub audit. The DeityDB release `v2.1.38` was unresolved; its candidate main commit is recorded instead. MACULA sources are distinct from the resource index. No external code is vendored or executed.

## Local verification

From the SacredGeoCore root after copying the package's files into the checkout:

```sh
python -m ecosystem.validate
python -m unittest tests.test_registry tests.test_modal_firewall -v
python -m unittest discover -s tests -t . -v
python -m smc reproduce
python -m smc verify
```

The existing kernel workflow already discovers the two new unittest modules. No workflow changes are needed for these tests. The JSON Schema files describe the wire contracts; the stdlib validators implement shape, type and stricter cross-record checks explicitly rather than using a JSON Schema engine. `policy.json` documents the fixed Phase I–II policy; it is not a runtime override. Activation is disabled for every dependency in this version, even if a license is recorded. An audit claim in the registry alone is not evidence of approval. Registry validation does not prove that commit objects exist remotely; provenance validation does not verify artifact bytes. All new records remain staging metadata, not canonical SMC receipts.

## Phase III gate

Complete license and data-rights review, define a separate reviewed activation policy, verify actual artifact digests and toolchain provenance, implement isolated execution, reject incomplete or untrusted proof outputs, and pass verification through the original Claim Firewall. Do not change existing reproduction status without satisfying its separate protocol.
