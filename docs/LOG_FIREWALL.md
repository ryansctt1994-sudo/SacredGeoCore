# LOG.FIREWALL — ecosystem epistemic boundary

**Derivability is not ontology. Satisfaction in a model is not existence in the world.**

This additive staging layer complements `docs/CLAIM_FIREWALL.md`. No `smc/` code, canonical receipts, witness status or trusted kernel evidence is modified.

- Syntactic derivability `Γ ⊢ₗ φ` is relative to assumptions and inference rules.
- Model satisfaction `M ⊨ φ` is relative to a specified structure and semantics. A model of Γ establishes satisfiability, not the intended-world truth of Γ. Soundness of a calculus is a distinct mathematical property.
- Empirical and historical claims require their own admissible evidence under the original firewall; theological interpretations remain interpretations.

| Rule | Forbidden inference |
|---|---|
| MODAL_DERIVATION => EMPIRICAL_EXISTENCE | Conditional modal theorem to real-world existence |
| MODEL_CONSISTENCY => AXIOM_TRUTH | Satisfiability to intended-world truth |
| ONTOLOGY_LINK => HISTORICAL_DEPENDENCE | Taxonomic edge to documented borrowing |
| EMBEDDING_COSINE => THEOLOGICAL_IDENTITY | Similarity score to doctrinal equivalence |
| EXTERNAL_PROVER => KERNEL_R2 | External proof check to independent kernel reproduction |

`audit_transition` rejects these pairs by name, rejects unknown pairs, and permits only explicitly listed non-evidentiary staging destinations. It is a typed interface, not a natural-language classifier; all future adapters must route through it. Independent historical or empirical evidence can support a new claim through the existing firewall, but cannot justify one of the forbidden inferences.

Phase I–II proof records are always `UNVERIFIED` and `evidentiary: false`. Their provenance fields must match a registered commit and contain a syntactically valid SHA-256 digest. Validation does not fetch, hash or execute external artifacts, certify proof correctness, or establish the independence of a witness. A caller cannot promote a record by changing its status. Phase III must add actual artifact verification, isolated execution, trusted verifier-generated evidence, and a reviewed admission path through the existing firewall before formal proofs can enter FORGE.
