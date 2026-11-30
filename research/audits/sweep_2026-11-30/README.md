# GROK-RAVEN sweep — 2026-11-30 (afternoon)

Scope: all branches of `ryansctt1994-sudo/SacredGeoCore` as of 2026-11-30 15:40 CST.
Base of this branch: `loom-bridge-v0.1 @ b9db833`. Nothing here edits a receipt,
snapshot, evidence level or O0 status. Tests in
`tests/test_adversarial_sweep_2026_11_30.py` are **expected to fail** on this base.

## 1. round(x, 12) canonicalisation is brittle (COUNTEREXAMPLE_FOUND)

`research/lab/mythic_compression_demo.py:67-74` canonicalises `sum(...)/n` with
`round(value, 12)`. The committed parameters happen to pass on 3.11/3.12/3.13.

`round12_seed_sweep.py` emulates both CPython reductions (3.11 left fold, 3.12+
Neumaier; emulations self-checked against the real `sum()`), over seeds 0..199,
both arms, trial counts {50,100,200,300,400,500,1000}: 11,200 field cases.

* raw float means differ between reductions in 4,613 / 11,200 cases (41%);
* after `round(x, 12)` they still differ in **2** cases:
  (seed 113, selected, n=200, precision) and (seed 160, selected, n=400, precision).

`round12_counterexample.py` confirms on real interpreters (seed 113, n=200):
selected precision = `0.551474887488` on 3.11.18 and `0.551474887489` on 3.12.15/3.13.18.
The exact mean is 7963493308493773/14440355289360000 = 0.55147488748850007886…,
i.e. 7.9e-17 above a 12-decimal rounding boundary — closer than one ulp.

Failure model: a field fails when its exact value lies within ~|Δsum|/n of a
1e-12 grid boundary, so the per-field rate is ~1e-4 and grows with the number of
fields, seeds and parameterisations. Rounding does not remove the dependence; it
only makes it rare. The exact-rational fix on `grok/python311-mythic-snapshot`
gives identical output for this counterexample on 3.11 and 3.13.

## 2. LOOM→FORGE import firewall is a substring scan (test weakness)

`tests/test_loom_bridge.py:54-60` forbids only the substrings
`import research.bridge`, `from research.bridge`, `docs.loom`, and only in `smc/`
(not `witness/`). All six evasions in the adversarial test pass it, e.g.
`from research import bridge`, `import research.lab...`, `importlib.import_module(...)`,
reading `research/bridge/claims.json` by path. An AST-based check (in the test)
catches all six; it is offered as the negative control / replacement design.

## 3. Numeric-symbolism demo: conclusion robust, framing overstated (PASS_WITH_LIMITATIONS)

`numeric_null_rank.py` reproduces the snapshot exactly and adds:

| null frame | null mean coverage | P(cov ≥ 381) | 369 hits | 432 hits | both |
|---|---|---|---|---|---|
| 1..150 (prereg) | 355.6 | 42/201 | 105 | 120 | 68 |
| 1..100 | 332.9 | 21/201 | 81 | 141 | 63 |
| 1..200 | 382.0 | 113/201 | 127 | 121 | 79 |
| 1..300 | 390.1 | 138/201 | 144 | 140 | 97 |
| 1..150, mod-3-matched (6/10 multiples of 3) | 353.7 | 39/201 | 106 | 154 | 80 |

"Both 369 and 432 derivable" happens in 31–49% of null palettes under every frame
tried, so "bare derivability is weak evidence" survives. But:
* the PR text calls the controls "matched"; they are matched on palette size only;
* the palette's coverage rank (p from 0.10 to 0.69) is frame-dependent; the
  frame (1..150) is a researcher degree of freedom not justified in the prereg;
* the snapshot reports no rank / p-value / uncertainty for coverage at all.

## 4. Provenance locator errors (PROVENANCE_INSUFFICIENT, verified 2026-11-30)

* `research/historical/metatron_shaddai_314.json`: URL `Sanhedrin.38b.21` points
  to the Sodom / Lemekh exchange. The Metatron passage ("ששמו כשם רבו", worship
  refused) is Sanhedrin 38b:19–20 in Sefaria's segmentation. The Talmud passage
  itself contains no gematria; only Rashi (Exodus 23:21:3, verified) gives
  מטטרון = שדי.
* `research/historical/overlapping_circles_provenance.json`: `source_id`
  `MET-81.10.94` is linked to Met object 250734, whose accession number in the Met
  Open Access API is **19.102**, not 81.10.94. The other two (36.3.11, 17.194.317)
  match, as do their dates.
* `research/historical/sefer_yetzirah_32_paths.json`: no edition/recension, no
  composition date, no manuscript date. Sefaria's Hebrew base is the Warsaw 1884
  printed edition, not a critical edition (e.g. Hayman 2004); recension differences
  are listed only as an open question.
* `research/specs/sriyantra_chiodo_minimal.json`: all 7 (ii) pairs and 12 (iii)
  triples match Chiodo, C. R. Math. 359 (2021) 377–397
  verbatim (English version, §1, p. 383). The 4-parameter family is the paper's statement (6 DOF after (ii)–(iii),
  minus 2 for (i)); a naive count (27 triangle params + 2 circle − 23 equations − 2
  gauge = 4) agrees.

## 5. Not hazards (bounded search)

* mythic `_transmit` iterates `range(feature_count)`; set iteration order never
  feeds the RNG.
* `smc/gematria/stats.py` uses `Fraction` throughout; receipts forbid floats.
* numeric demo `coverage_mean` is int-sum / int — exact before the one division.
* Full suite + `smc reproduce` + `smc verify` byte-identical on 3.11.18, 3.12.15,
  3.13.18; mythic/numeric snapshot tests also pass on 3.10.22 and 3.14.10;
  `PYTHONHASHSEED` ∈ {0, 1, 4242, random} gives identical results.
* Residual forward hazard: `random.sample`/`shuffle` are not covered by Python's
  reproducibility guarantee (only `random()` is); all LAB/GEC nulls depend on them.
