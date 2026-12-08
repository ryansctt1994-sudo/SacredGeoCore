# LOOM × FORGE Bridge Register

Version: **LOOM-BRIDGE/0.1**

This register makes cross-layer interpretation explicit and machine-checkable.

Each record must:

1. have an interpretive claim type only;
2. set `evidentiary` to `false`;
3. depend only on known FORGE object IDs already present in the committed reproduction report;
4. state the interpretation separately from the underlying FORGE result;
5. list what the interpretation does **not** establish;
6. carry no operational authority.

The test suite enforces these constraints in `tests/test_loom_bridge.py`.

## Lifecycle

```
FORGE object
   |
   v
LOOM interpretation
   |
   +--> remains interpretation
   |
   +--> motivates a new BRIDGE/LAB hypothesis
                 |
                 v
          independent evidence
                 |
                 v
          new typed FORGE claim
```

A later empirical or historical result is a **new claim**, not a promotion of the symbolic one.

## Initial scope

The first register intentionally uses only existing v0.1 objects:

- `SGC.PENTAGRAM.PHI`
- `SGC.VESICA`
- `SGC.PLATONIC`
- `GEC.HEBREW.SYSTEMS`
- `EXM.HURWITZ_LADDER`

This establishes the bridge discipline before importing broader Cosmic Loom source material.
