# LOOM audit errata — 2026-11-30

These are limitations and corrective work identified after the v0.1 experiments.
They do not amend the original preregistration, alter numerical snapshots,
establish independent reproduction, or promote any evidence or authority.

## Numeric symbolism demo

The original protocol samples ten distinct integers uniformly from 1..150.
The control is **palette-size matched only**, not matched for magnitude,
distribution, arithmetic structure or historical selection process.
Where v0.1 uses "matched random palettes", read it with this narrow meaning.
The sampling frame is a demonstration choice, not a justified historical null.
The reported adversarial sensitivity sweep found coverage-tail probabilities
varying from about 0.10 to 0.69 with the sampling frame; this is an audit report,
not a result independently reproduced here. The original focal-target hit
rates are conditional on the specified grammar and random-palette model.
Neither the demo nor the sensitivity sweep tests divine intent.

For a new version, preregister alternative control families, justify the
sampling frames and statistics, report sensitivity and uncertainty, and keep
the original snapshot as a historical record. Do not select a preferred null
after inspecting the results.

## Determinism and firewall

The seed-113, 200-trial counterexample refutes general cross-version
determinism of the round-to-12 approach. See stacked PR #11 for exact
aggregation. Random sampling algorithm stability is a separate obligation.
The AST import/reference regression check covers both smc/ and witness/ and
the reported bypass spellings. It is not a runtime sandbox, transitive
dependency proof, or guarantee against constructed strings or dynamic code.

## Remaining record obligations

The audit identified missing assumptions, method, negative controls,
uncertainty, evidence ceiling and reproduction status across research records.
A schema migration must define these fields and explicit not-applicable or
unknown states without fabricating evidence. Sefer Yetzirah edition/recension,
Metatron chance-match base rates and statistical control redesign remain open.

No R2 status or operational authority is asserted by this erratum.
