# Protocol v0.1 — leakage-free cold-start benchmark for ncRNA–disease association prediction

**Prepared:** 2026-11-07  
**Status:** working protocol. Gates are contingency checkpoints only; changes require a dated entry in `docs/decision_log.md`.

---

## 1. Purpose

We test whether reported ncRNA–disease association (NCDA) performance survives evaluation on entities that were genuinely unseen during training, and whether strong content features can recover the lost performance.

The contribution is a **reusable, leakage-audited benchmark**, not a new architecture. The paper is structured as an adversarial evaluation:

1. Reproduce the optimistic regime (random pair splits).
2. Move to cold-start regimes (disease-, family-, cancer-, degree-matched, temporal).
3. Compare strong content baselines with graph models under an equal tuning budget.
4. Audit and publish the leakage controls.
5. Report where the claim holds and where it does not.

A well-executed negative result is an acceptable outcome. A weak positive result produced by leakage is not.

---

## 2. Claims to test

### Primary claim

Under cold-start splits, complex graph models lose much of their apparent advantage; properly tuned content features recover most of the performance, while warm-start matrix completion does not transfer.

### Operational hypotheses

| ID | Hypothesis | Falsified if |
|---|---|---|
| H1 | Random splits overstate performance relative to at least one cold-start split. | The cold-start drop is absent or unstable across repeats and seeds. |
| H2 | A tuned content-only model is competitive with the best graph model under cold-start evaluation. | Graph models beat content by a pre-specified margin with a paired 95% CI excluding zero. |
| H3 | Warm-start matrix completion cannot score truly cold entities. | A warm-start MC variant transfers without using test labels or test-node IDs. |
| H4 | Text embeddings add little beyond sequence/ontology features in the main benchmark. | The literature-aware ablation gives a large, stable, leakage-controlled gain. |
| H5 | Disease ontology leakage can materially inflate cancer-held-out results. | Removing ancestor/descendant overlap does not change conclusions. |

“Competitive” must be defined before looking at results. Default: the content model's macro AUROC is within 0.03 of the best graph model, or is better, with a paired CI that does not show a graph advantage larger than 0.03.

---

## 3. Study design

### 3.1 Unit of analysis

A **pair** is `(ncrna_id, disease_id)`. Multiple evidence records for the same pair are collapsed:

- `label = 1` if any included source reports a direct, experimentally supported association.
- `year` = earliest publication year among supporting records.
- `sources` = sorted set of contributing databases.
- `pmids` = sorted set of supporting PubMed IDs.
- `evidence_count` = number of distinct supporting records.

Pair-level duplicates across databases are removed before splitting. Source-specific evidence is retained in a separate provenance table.

### 3.2 Inclusion criteria

- *Homo sapiens* only.
- Experimentally supported associations only; exclude purely predicted associations.
- Direct ncRNA–disease associations; exclude indirect associations mediated only by a third molecule unless the source explicitly labels them direct.
- Disease name must map to a DOID node; mapping quality is checked only if it blocks a defensible analysis.
- ncRNA must map to a stable identifier in the source vocabulary and, where required, to a sequence.
- For temporal analyses, a valid publication year is required.

### 3.3 Exclusion criteria

- Plant, mouse, or other non-human records.
- Disease names that are phenotypes, cell lines, drugs, or free-text descriptions without a DOID mapping.
- Ambiguous ncRNA identifiers that cannot be resolved to one sequence or one genomic locus.
- Duplicate records that survive pair collapsing.
- Associations found only in retracted papers (record and exclude; keep a log).

### 3.4 Data sources

| Source | Role | Version policy |
|---|---|---|
| HMDD | primary miRNA labels | pin exact release; record download date |
| LncRNADisease | primary lncRNA labels | pin v3.x; record download date |
| circR2Disease | circRNA stress test | pin v2.x |
| MNDR | optional union / sensitivity | pin v3.x; never silently mix with primary |
| DOID | disease ontology | pin OBO release and URL |
| miRBase | miRNA sequences and families | pin release |
| GENCODE | lncRNA locus, host gene, biotype | pin release |
| PubMed | temporal metadata | use PMIDs from source records; do not infer missing years |

**No source is used to define labels and features in a way that creates circularity.** If a database supplies both an association and a feature derived from that association (e.g., a “disease similarity” computed from the full label matrix), the feature is recomputed from training folds only or excluded.

---

## 4. Harmonization and mapping audit

### 4.1 Disease mapping

Pipeline:

1. Normalize the raw disease string (Unicode, case, punctuation, trailing qualifiers).
2. Exact match against DOID primary names and exact synonyms.
3. Exact match through MeSH identifiers where the source provides them and DOID has an equivalent xref.
4. Candidate generation with ontology-aware string similarity and manual review.
5. Two independent human curators assign one of:
   - `mapped` — one unambiguous DOID;
   - `ambiguous` — two or more plausible DOIDs;
   - `unmapped` — no acceptable DOID.
6. Adjudicate disagreements; record the final DOID and rationale.
7. Freeze `disease_mapping_v1.csv` and its hash.

The AI may generate candidate mappings, normalize strings, and draft adjudication notes. It may **not** serve as the two independent human curators for the publication audit.

### 4.2 Mapping thresholds (used only if the checkpoint is invoked)

- Mapping coverage: **≥85%** of distinct disease strings, with a target of 90%.
- Ambiguous terms: **<5%** of distinct disease strings after adjudication.
- Double-curated: 100% of mapped strings have two curator records.
- Inter-curator agreement: report Cohen's kappa; investigate any kappa <0.60.
- Every mapped term has a provenance trail: raw string → candidate → final DOID → curator IDs.

If coverage is below 85% after adjudication, do not push through. Switch to HMDD-only (cleanest vocabulary) or rescope the project.

### 4.3 Association harmonization

- Resolve ncRNA identifiers to a canonical ID and sequence where possible.
- Collapse to unique pairs; keep provenance.
- Build a disease ontology closure table (ancestors and descendants) from the pinned DOID release.
- Flag associations whose disease is an ancestor/descendant of another disease in the same analysis; these are handled by split-specific exclusion rules, not deleted globally.
- Freeze `associations_v1.parquet` (or CSV) with a schema version and content hash.

---

## 5. Labels and negative sampling

### 5.1 The negative-label problem

The source databases contain positives, not verified negatives. “Not listed” is not proof of absence. We therefore treat negatives as **sampled unobserved pairs** and report the sampling design explicitly. This is a ranking benchmark, not a claim about biological absence.

### 5.2 Default negative design

For each positive pair:

- Sample `k` negatives from pairs not present in the union of all included positive sources.
- Exclude pairs whose disease is the same as the positive disease? No — negatives are disease-specific. For a given disease, candidate ncRNAs are sampled; the disease is fixed.
- Use degree-matched sampling: candidate ncRNAs are drawn from the same degree decile as the positive ncRNA, and candidate diseases from the same degree decile as the positive disease when the split is disease-held-out.
- Default ratios: **1:1** for the main balanced evaluation and **1:5** for a sensitivity analysis.
- Generate negatives **within each split's candidate universe**, not globally before splitting, so a test negative cannot be a training positive and cold-start test pairs actually involve the held-out entity.

### 5.3 Hard exclusions for negatives

- Any pair present in any included positive source (union), including sources not used for the current fold.
- Any pair with the same ncRNA and a disease that is an ancestor/descendant of the positive disease? No: this would remove biologically plausible negatives and bias the task. Do not apply ontology exclusion to negatives unless a specific sensitivity analysis requires it.
- Any pair whose ncRNA family is held out but whose family member appears as a positive for the same disease? This is a positive, not a negative; the union exclusion handles it.

### 5.4 Reporting

Report the negative sampler, ratio, degree-matching tolerance, and seed. Repeat the main analysis at 1:1 and 1:5. If conclusions depend on the negative ratio, say so.

---

## 6. Split definitions

All splits use **grouped** partitions: every pair involving a held-out entity goes to the same partition. Each split is repeated with multiple partition seeds. The test set is never used for early stopping, feature fitting, similarity computation, or hyperparameter selection.

Let `K` be the number of folds (default 5) and `R` the number of repeated partitions (default 10). For grouped K-fold, each fold serves once as test; a rotating adjacent fold serves as validation; the rest are training.

### 6.1 Random pair split (optimistic reference)

- Randomly assign pairs to train/validation/test (70/15/15), stratified by label.
- Repeats: 10.
- This is intentionally leaky at the entity level and is reported only as the optimistic reference.

### 6.2 Disease-held-out

- Group by `disease_id`.
- All pairs for a disease are in exactly one fold.
- Test diseases are absent from training and validation.
- Repeats: 10 independent grouped partitions.
- This is the primary cold-start regime for a new disease indication.

### 6.3 ncRNA-family-held-out

- Group by `family_id` for miRNAs (seed family and/or sequence cluster; choose one primary definition and report the other as sensitivity) and by `cluster_id` for lncRNAs (sequence cluster; host-gene/locus as a secondary grouping).
- All members of a family/cluster are held out together.
- Test families are absent from training and validation.
- If a family label is missing, use the entity ID as a singleton group and report the missingness rate.
- Repeats: 10.

### 6.4 Cancer-held-out with DOID closure

- Test set: cancer diseases from the DOID neoplasm subtree (or a pre-registered cancer list).
- Training set: non-cancer diseases only.
- Validation set: a disjoint fold of cancer diseases, or a pre-registered non-cancer validation set. Validation cancer labels are never used for test.
- Exclude from training any disease that is an ancestor or descendant of any test cancer or validation cancer. Also exclude diseases that share an ontology ancestor at a pre-specified depth if sensitivity analysis requires it.
- Repeats: 10 partitions of the cancer diseases into folds; the non-cancer training pool is fixed except for ontology exclusions.
- Report how many diseases and positives are lost to the closure exclusion.

### 6.5 Degree-matched cold start

- Hold out entire ncRNAs or diseases, not pairs.
- Assign entities to folds so that the degree distribution (number of positives per entity) is balanced across folds. Default: sort entities by degree, assign in snake order to folds, then verify standardized mean differences (SMD) <0.10 for degree between train and test.
- Primary version: hold out ncRNAs, because ncRNA degree is a strong popularity signal.
- Secondary version: hold out diseases.
- Repeats: 10; re-randomize within degree strata.
- Purpose: separate “cold start” from “low-degree entity” effects.

### 6.6 Temporal split by publication year

- Use the earliest supporting publication year for each pair.
- For a cutoff year `T` and gap `g`:
  - train: year ≤ T − g;
  - validation: T − g < year ≤ T;
  - test: year > T.
- Primary cutoffs: pre-register 2–3 cutoffs with enough test positives (e.g., 2015, 2018, 2020; final choice depends on the data).
- Report two variants:
  - **temporal-warm:** test pairs may involve entities seen before T;
  - **temporal-cold:** test pairs must involve at least one entity with no positive before T.
- Text embeddings are excluded from the main temporal analysis. If used in the ablation, they must be built only from abstracts published before the cutoff. A PubMedBERT-style model pretrained on the full PubMed corpus is still literature-aware and cannot be treated as leakage-free for temporal claims.

### 6.7 Split artifacts

For every split, write:

- `assignments.csv` / `.parquet`: one row per pair per repeat per fold with `partition`, `label`, `year`.
- `entities.csv`: entity-level fold assignments and cold-start status.
- `manifest.json`: strategy, K, repeats, seeds, source file hashes, code commit, ontology release, timestamp, and a content hash of the assignments.
- `audit.json`: output of the leakage audit.

Frozen splits are versioned (e.g., `v1.0`) and never edited in place. Any change creates a new version.

---

## 7. Leakage invariants

These are hard assertions. A split that violates any of them cannot be used for a reported result.

### 7.1 Pair and entity disjointness

- No pair appears in more than one partition within a repeat/fold.
- For disease-held-out: no disease ID in both train and test; same for validation.
- For family-held-out: no family/cluster ID in both train and test.
- For degree-matched entity holdout: no held-out entity ID in train.
- For cancer-held-out: no test cancer in train; no ontology-related disease in train after closure exclusion.

### 7.2 Graph leakage

- The training graph contains only training positives (plus optionally training-only feature-similarity edges).
- Test nodes are isolated in the training graph.
- No test–test edges are used to fit features, similarities, or model parameters.
- For inductive models, test node features are transformed with training-fold statistics only.

### 7.3 Feature leakage

- Sequence k-mer vocabulary, TF-IDF/IDF, SVD, scaling, and clustering are fit on training data only.
- Disease ontology features may use the external ontology graph, but any association-derived disease similarity is computed from training labels only.
- miRNA family and lncRNA cluster assignments are external annotations; they are allowed, but must not be derived from the test labels.
- Text embeddings are excluded from the main feature set and handled as a separate, clearly labeled literature-aware ablation.

### 7.4 Temporal leakage

- No training pair has a publication year after the cutoff.
- No feature is fit on post-cutoff labels.
- No text embedding is trained on post-cutoff abstracts in the temporal ablation.
- Disease ontology releases are pinned; if the release postdates the cutoff, report that the ontology is a static external resource and run a sensitivity analysis with an older release if available.

### 7.5 Duplicate and provenance leakage

- Duplicate pairs across databases are collapsed before splitting.
- A positive in any source is never used as a negative.
- Retracted records are removed and logged.
- Source-specific evidence is not used to construct test labels after the split.

---

## 8. Features

All features are computed per entity and then combined per pair. The main feature set is **leakage-free** and excludes literature-derived text embeddings.

### 8.1 ncRNA features

| Feature block | miRNA | lncRNA | circRNA |
|---|---|---|---|
| Sequence composition | k-mer (k=3–5), length, GC | k-mer (k=3–6), length, GC | back-splice junction k-mer, length |
| Family / cluster | miRBase family, seed family, sequence cluster | GENCODE locus, host gene, sequence cluster (CD-HIT-EST) | host gene, sequence cluster |
| Structure / annotation | mature/miRNA arm, conservation if available | biotype, exon count, transcript length | exon count, junction type |
| Expression | optional, only if pre-cutoff and train-only normalization | optional | optional |

### 8.2 Disease features

- DOID ancestor binary vector (ontology graph, external).
- Ontology semantic similarity (Resnik/Lin) from DOID, computed independently of labels.
- Disease name tokens only if they are not derived from test literature; default off.
- Disease degree is a **baseline**, not a content feature; do not include it in content-only models.

### 8.3 Pair features

- Concatenation of ncRNA and disease vectors.
- Elementwise product and absolute difference.
- Cosine similarity between sequence/ontology embeddings.
- No ID embeddings in content-only models.

### 8.4 Text-embedding ablation

- Biomedical language model embeddings of disease descriptions and/or abstracts.
- Labeled **literature-aware**, never “leakage-free.”
- Two versions:
  1. static disease-name/definition embeddings (less risky);
  2. abstract embeddings, restricted to pre-cutoff years for temporal analysis.
- Report separately; do not mix into the main feature set.

---

## 9. Models and tuning

### 9.1 Baselines

1. **Popularity:** score by training ncRNA degree, disease degree, or their product; for a cold entity, use the non-cold side only. Report all three variants.
2. **Content-only ridge:** L2 logistic/linear model on pair features.
3. **Content-only gradient boosting:** LightGBM or XGBoost on pair features.
4. **Content-only kNN:** cosine/Euclidean kNN in feature space.
5. **Popularity + content:** add training degree features to the content model.
6. **Content dual encoder:** two MLPs (ncRNA, disease) with dot-product interaction; no ID embeddings.
7. **Warm-start matrix completion:** ALS or BPR on the training pair matrix with ID embeddings; cold entities cannot be scored, so report “not applicable” rather than a fake number. Include a feature-mapped fallback only as a separate inductive variant.
8. **SIMCCDA/SIMCLDA-style inductive model:** similarity-based matrix completion using training-only similarities and feature mappings.
9. **GNN 1:** GraphSAGE-style inductive encoder using content features and training edges.
10. **GNN 2:** relation-aware GNN (R-GCN or HGT) over the ncRNA–disease bipartite graph, with content features and edge types (miRNA/lncRNA/circRNA).

### 9.2 Fairness rules

- Same input features for content and graph models where possible.
- Same negative sampler and candidate universe.
- Same outer splits.
- Same tuning budget (number of configurations and early-stopping protocol) for every model.
- Hyperparameters selected on validation folds only; the test fold is touched once.
- Report compute cost and wall-clock time.
- If a GNN cannot handle a cold entity without ID embeddings, that is a result, not an implementation failure; use a feature-based inductive variant to give graph models a fair shot.

### 9.3 Tuning budget

Default: 30 configurations per model per split strategy, sampled with a fixed random search or Bayesian optimizer, all evaluated on the same validation folds. The budget is fixed before seeing test results. Report the search space and the selected configuration for each seed.

### 9.4 Seeds

- 10 partition seeds for split generation.
- 10 model seeds for stochastic models.
- For computational efficiency, use the same 10 model seeds across split strategies; report the pairing.
- All final numbers are mean ± SD across seeds, with per-disease macro averages.

---

## 10. Evaluation

### 10.1 Candidate universe and ranking

For each test disease:

- Candidates are all ncRNAs in the analysis universe that are not known positives for that disease in the training data.
- Positives are the held-out test associations.
- Report both:
  - **full ranking** over all candidates;
  - **sampled ranking** with 1:99 negatives for comparability with prior work.

### 10.2 Metrics

- **Primary:** per-disease macro AUROC.
- **Secondary:** per-disease macro AUPR, Hits@10, Hits@50, MRR.
- **Calibration:** exploratory only (reliability diagram, ECE, Brier score), because the negative sampling design makes calibration claims fragile.
- Report micro and macro versions; macro is primary to avoid dominance by high-degree diseases.
- For each metric, report mean, SD across seeds, and 95% bootstrap CI over diseases.

### 10.3 Statistical testing

- Paired tests across the same split/model seeds:
  - Wilcoxon signed-rank for seed-level paired differences;
  - paired bootstrap over diseases for macro metrics.
- Report effect sizes and CIs, not only p-values.
- Correct for multiple comparisons within a figure/table family (Benjamini–Hochberg).
- Do not treat 10 seeds as 10 independent datasets if they share the same underlying pairs; use group-aware resampling where possible.

### 10.4 Stability criteria

A performance drop is “stable” if:

- the paired 95% CI of the drop excludes zero;
- the drop is in the same direction in at least 8/10 partition seeds;
- the drop is not explained by degree imbalance (SMD <0.10) or class imbalance;
- the result survives the 1:5 negative sensitivity analysis.

---

## 11. Leakage audit

### 11.1 Automated checks

The audit code checks:

1. Pair overlap across partitions.
2. Entity overlap for the relevant cold-start key.
3. Family/cluster overlap.
4. DOID ancestor/descendant overlap for cancer splits.
5. Temporal ordering and missing years.
6. Duplicate assignments.
7. Empty or tiny partitions.
8. Label balance and degree balance (SMD).
9. Test positives per disease (minimum count).
10. Hash consistency of split artifacts.

### 11.2 Negative-control permutations

- Permute labels within the training graph and verify that the model's test performance collapses to chance. This detects pipeline leakage, not biological signal.
- Permute entity IDs for cold-start keys and verify that the audit still catches the intended disjointness.
- Run at least one “null feature” model (random features) to establish the chance floor.

### 11.3 Embedding ablation

- Main features only.
- Main + static disease-definition embeddings.
- Main + abstract embeddings (literature-aware).
- Report the delta and the leakage caveats.

### 11.4 Publication

Publish the audit code, the audit JSON for every frozen split, and a table of violations found and fixed. The audit is a deliverable, not an appendix.

---

## 12. Contingency checkpoints

We run the plan in order. We do **not** stop at pre-set gates. Invoke a checkpoint only when:

- a go/no-go decision is blocked;
- a result is unstable or implausible;
- a scope change is being considered.

If the work is moving and the evidence is interpretable, record the diagnostic and continue.

### Gate 1 — harmonization (invoke only if mapping blocks progress)

If invoked, pass if:

- ≥85% of distinct disease strings map to DOID (target 90%);
- <5% ambiguous after adjudication;
- 100% double-curated with a documented adjudication;
- association table frozen with provenance.

If not invoked: record coverage, ambiguity, and known gaps; continue with the best defensible mapping.

If invoked and failing: diagnose whether the problem is source-specific; prefer the HMDD-only fallback; rescope only if the fallback also fails. Do not silently lower the target.

### Gate 2 — splits (invoke only if a split looks unstable or leakage is suspected)

If invoked, pass if:

- all hard leakage checks pass for every strategy;
- cancer closure exclusion removes the expected ancestor/descendant diseases;
- temporal ordering is correct;
- degree SMD <0.10 for degree-matched splits;
- each test fold has enough positives (pre-register the minimum, e.g., ≥50 pairs and ≥10 diseases);
- repeated partitions are stable in size and label balance.

If invoked and failing: fix the generator or drop the offending split. A failed split cannot appear in a results table. If every cold-start split fails, that is a real blocker; then decide whether to rescope.

### Gate 3 — pilot (invoke only if the result is ambiguous)

Run one content baseline, one warm-start matrix-completion baseline, and one inductive GNN under the same splits and tuning budget.

If invoked, pass if:

- at least one cold-start split shows a stable, interpretable drop relative to random;
- the content baseline is competitive under the same tuning budget (within the pre-specified margin);
- the result is not an artifact of degree or class imbalance.

If the pilot is weak: the paper becomes a robustness/negative benchmark. Decide explicitly whether that is worth the remaining two months.

### What is never contingent

- The leakage audit runs on every split, whether or not Gate 2 is invoked.
- No test pair, test label, or test–test similarity enters training.
- Frozen artifacts carry hashes and manifests.
- Results from an unaudited or failed split are not reported.

Gates are decision aids, not permission slips.

---

## 13. Timeline

| Week | Work | Checkpoint (only if needed) |
|---|---|---|
| 1 | Data acquisition, schema, entity resolution, start DOID mapping | — |
| 2 | Curate, adjudicate, freeze mapping | Gate 1 only if mapping blocks |
| 3 | Association harmonization, dedup, negatives, temporal metadata | — |
| 4 | Split generator, audit, stability checks | Gate 2 only if a split is unstable |
| 5 | Feature pipeline, content baselines | — |
| 6 | Pilot GNN + MC + content | Gate 3 only if the pilot is ambiguous |
| 7–8 | Full baseline suite, tuning, 10 seeds | — |
| 9 | Full GNN suite, ablations | — |
| 10 | Leakage ablations, temporal analysis, case study | — |
| 11 | Manuscript draft, figures, internal review | — |
| 12 | Preprint, Zenodo archive, submission | — |

Assumption: one full-time researcher plus AI assistance; CPU is sufficient for the ~10k-node / ~45k-edge graph, with a GPU optional; human curation support in weeks 1–2. If curation is single-person, report the mapping as single-curated and downgrade any claim that depends on inter-curator agreement.

---

## 14. Figures

1. **Design and splits:** data flow, DOID mapping, split families, leakage controls.
2. **Random vs cold-start performance:** paired deltas across strategies and models.
3. **Content vs GNN:** same-tuning-budget comparison with CIs.
4. **Warm-start vs inductive matrix completion:** including “not applicable” for truly cold entities.
5. **Leakage ablation:** random split, ontology-closure split, text-embedding ablation, negative controls.
6. **Case study:** top lung cancer predictions with literature evidence, explicitly flagged as exploratory and not a clinical claim.

---

## 15. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Disease vocabulary too noisy | mapping audit becomes the bottleneck | HMDD-only fallback; manual adjudication; report coverage |
| “Negative” pairs are hidden positives | Inflated or unstable metrics | Union exclusion; 1:1 and 1:5 sensitivity; state the assumption |
| Cold-start split too small | Unstable estimates | Pre-register minimum positives; pool folds; report CIs |
| Graph models are straw men | Weak claim | Include feature-based inductive GNN; equal tuning budget; same features |
| Text embeddings leak future literature | Invalid temporal claim | Exclude from main; time-stamped ablation; label literature-aware |
| Matrix completion cannot score cold entities | Trivial result | Report “not applicable”; compare only on warm entities; include inductive variant |
| Single curator | mapping audit weak | Recruit a second curator; otherwise downgrade any inter-curator claim |
| Compute limits | Fewer seeds/repeats | Freeze a reduced but pre-registered budget; report it |

---

## 16. Open decisions

1. Confirm HMDD v4 as the primary miRNA source and MNDR v3 as optional.
2. Confirm 1:1 and 1:5 degree-matched negatives.
3. Confirm miRNA family definition (seed family vs sequence cluster) as primary.
4. Confirm the cancer list and ontology depth for exclusion.
5. Confirm temporal cutoffs after seeing year distributions.
6. Confirm compute budget and whether 10 model seeds × 10 split seeds is feasible.
7. Confirm journal target and whether a negative benchmark is acceptable.

Record decisions in `docs/decision_log.md`.
