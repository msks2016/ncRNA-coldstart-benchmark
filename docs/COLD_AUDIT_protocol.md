# COLD-AUDIT: a leakage-free evaluation protocol for cold-start ncRNA–disease prediction

**C**overage-aware, **O**ntology-tiered, **L**eakage-free **D**isease-cold **AUDIT**.

COLD-AUDIT is a protocol, not a predictor. It specifies what must be frozen, audited, reported and compared before a cold-start claim can be interpreted.

## Protocol

1. **Freeze inputs.** Hash raw releases, candidate sets, entity tables, split assignments and manifests.
2. **Tier the disease vocabulary.** Use MeSH as the primary disease layer; report DOID coverage and treat DOID as a sensitivity layer rather than silently discarding unmatched records.
3. **Build the split.** Generate the split family and repeat; never use test labels to construct the training graph.
4. **Audit before modelling.** Run the COLD-AUDIT audit suite (A1–A15 and A6b). A split that fails a hard audit is not evaluable.
5. **Fit on train, tune on validation.** No test pair, test disease or test prevalence may influence feature construction, model selection or thresholds.
6. **Rank globally.** Rank each test positive against same-type candidates with the target excluded; do not sample test negatives.
7. **Report coverage.** A model that cannot score a cold disease is *unsupported*, not assigned chance. Report both the scoreable fraction and the conditional metric.
8. **Compare with type-matched popularity.** Report ΔMRR = MRR_model − MRR_type-matched popularity, with paired bootstrap CIs over diseases; for the GraphSAGE run-level disease-cold comparison, resample the 15 fold/seed runs.
9. **Apply the decision rule.** A cold-start claim is supported only when coverage ≥ 0.90 and the 95% CI lower bound of ΔMRR is above zero. Otherwise report the result as unsupported or negative.
10. **Release artifacts.** Publish splits, audits, hashes, code, seeds and per-disease predictions.

## Leakage taxonomy and audit mapping

| Leakage axis | Audit IDs | Failure mode | Control |
|---|---|---|---|
| Entity identity | A1, A2, A3, A4, A5, A15 | Same disease, ncRNA, family or node in train and test; degree-matched entity leakage; test nodes in training graph | Entity-disjoint splits; graph isolation checks |
| Ontology/vocabulary | A6, A6b | Parent/child or ancestor/descendant disease leakage; tier bypass | DOID closure; MeSH-primary/DOID-sensitivity tier audit |
| Temporal | A7, A8 | Future associations or future diseases enter training | Time-cutoff and gap checks |
| Popularity/degree | A12 | Degree imbalance explains apparent performance | Degree matching; type-matched popularity control |
| Label/candidate set | A9, A14 | Duplicate rows; negatives that are actually positives; candidate-set leakage | Deduplication; union-of-positives exclusion; target exclusion |
| Reporting/integrity | A10, A11, A13 | Empty/single-class partitions; unstable per-disease estimates; tampered artifacts | Minimum test support; manifest hashes; reporting template |

## Evaluation definitions

- **Coverage**: fraction of test pairs that a model can score at all. Unsupported pairs are not assigned chance-level performance.
- **Conditional MRR**: macro MRR over scoreable test pairs, computed per disease.
- **ΔMRR**: conditional MRR of a model minus conditional MRR of type-matched popularity.
- **Supported cold-start claim**: coverage ≥ 0.90 and the 95% bootstrap CI lower bound of ΔMRR > 0.

## Published baselines

- **Label propagation (LP).** One-step propagation of training labels through disease similarity derived from MeSH ancestry and disease-name tokens. It is a published label-propagation / network-consistency baseline (Zhou et al., 2003) and can score a disease with no training associations.
- **Network consistency projection (NCP).** Per-type NCP scores the ncRNA–disease association matrix through P = S_n A + A S_d, where S_n and S_d are ncRNA and disease similarity matrices and A is the training association matrix. It is a published network-consistency baseline (Gu et al., 2016) and can score a cold disease because disease similarity supplies a training-label path.
- **Graph convolutional network (GCN).** A two-layer bipartite GCN with the same node features, training edges and early-stopping protocol as the graph stress test (Kipf and Welling, 2017).

These baselines use the same splits, candidate sets, target exclusion and metrics as the rest of COLD-AUDIT.
