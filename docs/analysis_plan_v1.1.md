# Analysis plan v1.1-provisional

**Status:** **frozen for manuscript 2026-11-12**; no further model edits.  
**Target journals:** Briefings in Bioinformatics / Bioinformatics / Computational Biology and Chemistry (scope-dependent).  
**Primary cohort:** MeSH tier.  
**Sensitivity cohort:** DOID tier, 64.5% distinct-string coverage, 89.4% record coverage.

## 0. Mapping and provenance

- 2,723 disease strings human-reviewed.
- 443-row targeted second review with written attestation.
- Pre-adjudication exact-DOID agreement: 100% where both reviewers mapped.
- 64.5% DOID distinct-string coverage is an explicit limitation; it is **not** a validated 85% gate.
- 85% DOID expansion was evaluated and is not achievable without forced/incorrect mappings: only 163 of 967 unmapped/ambiguous strings have any DOID candidate.

## 1. Primary and sensitivity analyses

### Primary: MeSH tier

- 40,345 pairs; 27,903 main pairs after evidence filtering.
- 1,348 diseases; 5,495 ncRNAs.
- MeSH tree is the ontology for closure and family-aware splits.

### Sensitivity: DOID tier

- 38,555 pairs; 26,733 main pairs.
- 1,185 diseases; 5,719 ncRNAs.
- Report 64.5% distinct / 89.4% record coverage in every DOID table.
- Do not call DOID results full-coverage.

## 2. Hypotheses

- **H1:** graph-model advantage over content shrinks toward zero under disease-cold evaluation.
- **H2:** tuned content features recover most warm-start performance under size/class/cold controls.
- **H3:** warm-start matrix completion does not transfer to disease-cold.
- **H4:** ncRNA-degree popularity explains part of the warm-start advantage but not the cold result.
- **H5:** miRNA family-heldout is weaker than random; no family claim for lncRNA/circRNA.
- **H6:** temporal 2020/2021 degrades more than random.

## 3. Metrics and decision rules

- Per-disease macro AUROC/AUPR when a justified negative set exists.
- Global-ranking Hits@k, MRR, percentile rank when no sampled test negatives.
- Bootstrap 95% CI over diseases (1,000 resamples, fixed seed).
- Claim graph advantage only if paired bootstrap 95% CI excludes 0.
- Content recovery ratio with CI; do not interpret if denominator CI includes 0.
- Any hard audit failure stops the run.

## 4. Split ladder

Same test pairs where possible:

1. warm full;
2. size-matched warm;
3. size-and-class-matched warm;
4. disease-cold.

Gap decomposition: volume, class shift, pure coldness.

## 5. Content baseline

### Current pilot

Single fold `disease_heldout` repeat 0/fold 0:

| Model | Macro MRR | Hits@10 | Hits@50 |
|---|---:|---:|---:|
| popularity | 0.3072 | 0.2830 | 0.5047 |
| content logistic (ontology/name/degree) | 0.3138 | 0.2890 | 0.5185 |
| content GBDT | 0.2466 | 0.2197 | 0.4523 |

The current content model does **not** meaningfully beat popularity. This is a warning for H2, not a final result.

### Required feature upgrade

- miRNA mature sequence k-mers and seed family (miRBase; 1,078/1,468 IDs currently map).
- lncRNA sequence or gene-level features (Ensembl/GENCODE).
- circRNA sequence or host-gene features (circBase/CircR2Disease annotations, licensing permitting).
- disease semantic similarity and neighbor-weighted collaborative features.
- type-specific models, not one pooled model.

### Decision rule

If content cannot beat popularity by a meaningful margin after the feature upgrade, reframe the paper as a negative/benchmark result. Do not claim H2.

## 6. Matrix completion and graph models

- Warm-start matrix completion: SVD/ALS; test disease-cold transfer.
- Graph model: GraphSAGE/GCN/RGCN on the bipartite graph; inductive disease features; no test edges.
- Train negatives: training-visible entities only; test evaluation global ranking; no sampled test negatives.
- Ablations: ontology, degree, sequence, graph edges, negative sampler.

## 7. Canary and leakage

- Global-ranking popularity canary already run; permutation at chance.
- Tier-bypass check passes.
- No DOID/LOCAL rows in MeSH training.
- Re-run canary on any v1.2/rebuilt split.

## 8. Human review and AI disclosure

- A: 2,723 strings, one recorded reviewer ID.
- B: 443-row targeted review, written attestation, no AI.
- Do not claim three independent reviewers.
- Do not describe the full mapping as AI-assisted; report human review + targeted second review, and disclose any AI assistance used in drafting/tools per journal policy.

## 9. Freeze rules

- Do not freeze at 64.5% as validated.
- v1.1-provisional is for internal model development only.
- A frozen release requires either 85% DOID or a formal lower-gate decision with power analysis.
- No Zenodo DOI until final freeze and sign-off.

## 10. Run order

1. Content feature upgrade + pilot.
2. Content baseline on 10 repeats.
3. Matrix completion.
4. Graph models.
5. Full controls/ablations.
6. Statistical analysis.
7. Freeze/archive/manuscript.

## 5a. Type-specific pilot update (2026-11-12)

After sequence/family/host features and C=0.01 regularization:

| Type | Content MRR | Popularity MRR | Content percentile | Popularity percentile |
|---|---:|---:|---:|---:|
| miRNA | 0.1049 | 0.1062 | 0.8941 | 0.8916 |
| lncRNA | 0.1057 | 0.1054 | 0.7985 | 0.7550 |
| circRNA | 0.0094 | 0.0295 | 0.7967 | 0.2988 |

No type shows a meaningful MRR gain. H2 is **not supported** by the current
content representation. The paper will report the content baseline honestly and
focus the claim on the benchmark, leakage controls, popularity baseline, and the
graph cold-start stress test.

## 6a. Phase 3 pilot update (2026-11-12)

- Matrix completion rank 1: warm random MRR 0.1024; cold
  supported 0/5,580 pairs (structural no-cold path).
- GraphSAGE/MLP: warm random MRR 0.0955 vs type-matched popularity 0.1093
  (difference −0.0137, 95% CI −0.0218 to −0.0062); cold 0.1538 vs 0.1804
  (difference −0.0267, 95% CI −0.0404 to −0.0143).
- The graph model fails the reproducibility and beat-popularity gates.
- Automatic decision: freeze as a benchmark/negative result; do not claim graph
  advantage. The earlier broken GCN is discarded and not reported.


## 6b. Base R GraphSAGE result (frozen)

The hand-written R GraphSAGE/MLP ran on disease-heldout repeat 0/fold 0:

| Metric | GraphSAGE | Popularity |
|---|---:|---:|
| Test MRR | 0.1009439 | 0.1014366 |
| Validation MRR | 0.0895854 | 0.0874432 |

Paired difference: **−0.000493 MRR** (−1.23%); 95% bootstrap CI
**[−0.01756, +0.01573]**; CI includes 0. No significant graph advantage.

The gradient check passed (8.18e-09), the scoring trick matched (1.11e-16),
the tie formula is corrected, and the leak assertions/log and per-disease
output are generated by the script.

**Frozen interpretation:** fixed-budget negative result; no graph-advantage
claim. Do not run another architecture without a new hashed gate.
