# External research license audit — pending

Each entry is quarantined. The candidate commit is specified in `ecosystem/registry.json`; this checklist is not a license approval or a legal opinion.

| Source | Existing finding | Audit action |
|---|---|---|
| FormalTheology/GoedelGod | No recognized SPDX license in inspected metadata | Locate license/permissions at pin, check Coq/Isabelle/TPTP files and third-party notices |
| alozanoroble/godel-ontological-lean | No recognized SPDX license in inspected metadata | Locate author permission covering Lean sources, certificates and paper; do not assume public visibility grants reuse |
| Clear-Bible/macula-hebrew | SPDX NOASSERTION in metadata | Inspect dataset-specific licenses, upstream texts, annotations, attribution and redistribution terms |
| Clear-Bible/macula-greek | SPDX NOASSERTION in metadata | Audit separately from Hebrew, including individual editions, annotations and exports |
| jebboone/deitydb | MIT-style license text inspected; metadata NOASSERTION | Verify software scope and rights for source-derived records, citations and database exports |
| BibleNLP/awesome-bible-nlp | MIT repository metadata | Verify pinned notice; linked datasets are not covered by the index license |
| evoluteur/islamic-patterns | MIT repository metadata | Verify pinned notice, assets and transitive dependencies |

For every repository: record reviewer, review date, full commit, license file path and SHA-256, exact SPDX expression or custom terms, scope (code/data/assets), third-party notices, attribution and redistribution obligations, and approval decision. Record unresolved terms explicitly. A permissive code license does not automatically license datasets or publications. Do not activate dependencies in Phase I–II; future activation requires a reviewed policy and actual audit records.
