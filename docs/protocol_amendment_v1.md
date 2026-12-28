# Protocol amendment v1 — three-tier ontology and entity resolution

**Date:** 2026-11-07  
**Status:** adopted for v0.1 exploratory analyses.  
**Applies to:** all splits and models generated after this date.

---

## 1. Disease ontology is tiered

The hybrid disease layer is kept for data retention, but it is not used as a single hierarchy.

### Main analysis: MeSH tree

- Disease ID: MESH:<descriptor>.
- Hierarchy: MeSH tree numbers, dotted-prefix ancestry.
- Why: HMDD is MeSH-named; a single tree covers the largest share of the data and avoids cross-hierarchy blind spots.
- Cancer labelling: DOID is carried alongside for comparability.

### Sensitivity: DOID-only

- Disease ID: DOID:<id>.
- Hierarchy: DOID ancestors.
- Report the disease-class mix. DOID is more cancer-skewed than MeSH, so it is not a like-for-like main analysis.

### LOCAL: training only

- Disease ID: LOCAL:<normalized name>.
- No external hierarchy.
- Never a held-out test disease in an ontology-aware split.

This prevents a MeSH-only “Acute Lung Injury” from being treated as unrelated to a DOID “lung disease” simply because they live in different hierarchies.

Before any split, disease strings are unified into one concept ID: a DOID with a MeSH cross-reference inherits one canonical MeSH descriptor. For example, Gastric cancer and Stomach Neoplasms both become MESH:D013274. The concept layer is built before train/test assignment, not after.

---

## 2. Leaf-only ontology closure

For disease_closure_heldout:

- Test and validation diseases are leaves in the selected hierarchy (no descendants in the data).
- Every ancestor/descendant of a test or validation leaf is removed from training.
- Broad ancestors are training-only and cannot be test diseases in this split.

Why leaf-only: a naive closure that tests broad ancestors removes nearly all training data and can produce empty folds. Leaf-only closure preserves a usable training set while blocking the intended leakage.

A plain disease-heldout split (all diseases, entity disjointness only) is retained as a secondary comparison.

---

## 3. Entity resolution

- miRNA: lower-case hsa-...; miRBase precursor/mature mapping is still required.
- lncRNA: upper-case symbol; HGNC/Ensembl mapping and sequence clusters are still required.
- circRNA: upper-case name; host-gene/coordinate aliases are still required.

Case-fold canonicalization is a minimum fix, not a complete resolver. A future entity-resolution audit must report how many aliases remain.

---

## 4. Evidence filter

Main analysis:

- HMDD: exclude other.
- LncRNADisease: Causality == Yes.
- CircR2Disease: all.

Sensitivity: full evidence set.

---

## 5. Audit acceptance

Hard criteria: docs/audit_acceptance.md.

A deliberately leaky split must fail. The negative control injects a test disease into training and observes A2/A15 failures.

---

## 6. Cancer definition and controls

- One cancer label: DOID cancer (`DOID:162` descendants). MeSH C04 is **neoplasm**, used only as a sensitivity branch.
- The 55 unique cancer/neoplasm disagreement rows are adjudicated in `data/curation/cancer_label_adjudication.csv` before split v1.
- Temporal and common-test comparisons use size-matched and size/class-matched warm controls. Raw warm-vs-cold differences are not interpreted as a cold-start effect.
- Tier A excludes 4,267 pairs (9.6%), disproportionately rare/recent diseases. This is reported as a limitation.
- The family-heldout claim is **miRNA-only** in v1; lncRNA/circRNA groupings are out of scope until built.

## 7. Compute

The graph is ~10k nodes and ~45k edges. CPU is sufficient for the GNN phase; a GPU is optional.

---

## 7. Known gaps

- lncRNA/circRNA family-heldout needs sequence/host-gene annotation.
- Negative pairs are not generated.
- Final 10-repeat freeze is not done.
- Full mapping remains single-curated; subset double curation is planned.
