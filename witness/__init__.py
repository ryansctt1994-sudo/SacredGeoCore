"""Implementation-diverse witness for the SMC Reference Kernel.

RULE: this package must not import ``smc``.  It shares only data files
(``data/``) and the canonical-JSON specification (docs/RECEIPTS.md).
It re-derives each object's invariants by different representations and
algorithms; agreement of invariant digests is the reproduction signal.

Honesty note: same repository, same authoring process.  This is level R1
(implementation diversity), NOT independent reproduction by another party (R2).
"""
