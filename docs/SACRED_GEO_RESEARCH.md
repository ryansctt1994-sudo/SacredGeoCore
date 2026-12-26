# Sacred Geo Research Track

**Status:** scaffold / preregistration draft. No empirical Sacred Geo result is claimed by this document.

Sacred Geo is a separate empirical project inside this repository. It must not inherit the
evidentiary status of the exact-arithmetic Sacred Mathematics Core (`smc/`) merely because the
two projects share a repository.

## Research question

> Do sacred sites, archaeological monuments, mythic geographies, astronomical orientations,
> and environmental features exhibit reproducible spatial or temporal structure beyond what
> prespecified, sampling-aware null models predict?

The project permits broad hypothesis generation while sharply restricting claim promotion.

## Separation of domains

| Track | Object | Arithmetic / evidence | What a pass means |
|---|---|---|---|
| Sacred Mathematics Core (`smc/`) | mathematical constructions | exact arithmetic | stated finite checks passed |
| Sacred Geo (`sacredgeo/`) | measured Earth locations and historical records | empirical / floating-point with uncertainty | a specified statistic was reproduced under a specified dataset and null |
| LOOM / interpretive research | symbolism, myth, meaning | interpretive / historical | motivates or contextualizes hypotheses; does not establish physical mechanism |

No status automatically transfers across rows.

## Core evidence firewall

1. **Coordinate is observation; geometry is analysis; meaning is interpretation.**
2. **Visual alignment is not significance.** An alignment requires a prespecified statistic and
   an appropriate null distribution.
3. **Chronology constrains causality.** Temporal precedence and an independently supported
   transmission path are required before historical influence is claimed.
4. **Geographic separation does not imply cultural independence.** Trade, migration, common
   ancestry, and dataset construction can create dependence.
5. **Residual anomaly remains `UNKNOWN`.** It is not automatically evidence for divine action,
   extraterrestrials, lost advanced technology, or hidden global coordination.
6. **Discovery and confirmation data are different assets.** A pattern found while exploring
   cannot be relabeled confirmatory without an untouched holdout or a new dataset.
7. **Uncertainty must travel with the record.** Coordinates, dates, orientations, and
   classifications retain their uncertainty through downstream analysis.

## SG-001

`data/prereg_sg001_global_baseline.json` is the first draft preregistration for the Global
Sacred Landscape Baseline. It defines:

- discovery vs. confirmation datasets;
- inclusion, exclusion, and deduplication rules;
- spatial, landscape, and orientation hypothesis families;
- geography-, chronology-, and sampling-aware null requirements;
- multiplicity correction;
- a publication rule that includes negative and ambiguous results;
- an explicit prohibition on converting an unexplained residual into an exotic causal claim.

The preregistration is **not frozen yet**. It should be frozen only after the first real data
sources and control frames are chosen, before the confirmation dataset is inspected.

## Site record contract

`data/site_record_schema_v0.1.json` defines the intended machine-readable site record. Every
confirmatory row must carry, at minimum:

- coordinates plus uncertainty and datum;
- site type;
- chronology status;
- sacred / landscape associations;
- provenance;
- evidence grade.

The Python `SiteRecord` in `sacredgeo/site.py` is deliberately smaller than the full JSON
research record. It provides a typed computational core for coordinates and chronology while
the schema carries the richer archival metadata.

`python -m sacredgeo.records FILE.json` checks a JSON array of full records against the
schema. It also applies rules the schema cannot express: `start_year` must not follow
`end_year`, `RANGE` needs both years, `DATED` needs at least one, and `site_id` must be
unique. Duplicate JSON fields and NaN or infinite numbers are refused.
`sacredgeo.records.to_site_record` converts a valid record to a `SiteRecord`. Passing
means a record is well-formed, not that its content is accurate or evidential.

## Computational baseline

`sacredgeo/site.py` currently provides:

- coordinate validation;
- chronology sanity checks;
- spherical great-circle distance;
- initial great-circle bearing;
- wrapped angular separation.

These are **measurement utilities**, not evidence of any Sacred Geo hypothesis.

### Ill-conditioned orientation (issue #27)

`initial_bearing_deg` is a *nominal mathematical* spherical bearing. Near coincident
points, antipodes, and a polar origin, a very small coordinate error can cause a
large azimuth change. An exactly rejected singularity does not make nearby
observations trustworthy.

`sacredgeo.assess_site_bearing(origin, destination)` uses the two
`SiteRecord.coordinate_uncertainty_m` values as stated radial error bounds.
If the combined error bounds reach a coincident or antipodal singularity, or
the origin error bound reaches a pole, it returns `UNSTABLE` and **no bearing**.
An exactly undefined nominal bearing returns `UNDEFINED` and no bearing.
Only `NON_SINGULAR_WITHIN_DECLARED_BOUNDS` carries a nominal bearing, under
the declared error assumptions. This label only excludes overlap with the three
singularity families; it does **not** bound the bearing's angular error.

A value of zero uncertainty is a mathematical idealization, **not** a claim
that real site coordinates are exact. The assessment does not estimate
confidence intervals, alignment significance, orientation survey errors,
datum transformations, or ellipsoidal/geoid-model uncertainty.
Future SG-001 H3 implementations must use the assessment and exclude
`UNSTABLE` / `UNDEFINED` rows from confirmatory orientation statistics,
with the exclusion policy preregistered. No H3 evidence-bearing pipeline
is implemented or approved by this change.

## Next evidence-bearing milestone

The next milestone should be a source-audited pilot dataset plus matched controls, followed by
a frozen SG-001 preregistration and a held-out analysis. A small, well-provenanced pilot is
preferable to a large scraped catalogue whose selection process is opaque.

Suggested first pilot: **Divine Feminine Sacred Landscapes**, because its inclusion criteria can
be defined independently of the geometric outcomes. Candidate variables include water,
caves, mountains, coastlines, lunar/Venus associations, and documented orientation, with
matched archaeological controls from the same regions and periods.

> Seek the pattern. Preserve the null. Let chronology constrain the story. Let reality veto
> the interpretation.
