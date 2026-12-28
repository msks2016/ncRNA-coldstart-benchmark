# Manuscript outline — v1.1 benchmark

**Working title:** *Cold-start generalization in ncRNA–disease association
prediction: a leakage-free benchmark, a strong popularity baseline, and a
fixed-budget graph stress test*

A softer title is advisable. “The limits of graph models” overclaims from one
architecture on one split. Use “fixed-budget graph stress test” unless a
published external model is added.

## Target

- **Stretch:** Briefings in Bioinformatics; Bioinformatics.
- **Realistic:** BMC Bioinformatics; Scientific Reports; Computational Biology
  and Chemistry.
- A rigorous benchmark with negative content/graph results is publishable, but
  not as a SOTA paper.

## Abstract skeleton

1. ncRNA–disease predictors report high performance, but leakage and
   popularity shortcuts complicate cold-start claims.
2. We built a leakage-free benchmark from HMDD v4, LncRNADisease v3,
   CircR2Disease v2, DOID and MeSH: 44,273 pairs, 2,723 reviewed disease
   strings, MeSH primary, DOID sensitivity.
3. 11 audited split families, 10 repeats, tier-bypass checks, raw hashes.
4. Popularity is a strong baseline; content features do not recover a
   meaningful gain; warm-start matrix completion has no cold-disease path;
   a fixed-budget GraphSAGE/MLP does not exceed popularity.
5. Contribution: benchmark + reproducibility + negative evidence, not a new
   predictor.

## Contributions

1. Leakage-free, audited splits across disease, closure, family, temporal,
   degree, cancer and random axes.
2. Human review of 2,723 strings + targeted second curation; DOID exact
   agreement reported; HMDD–DOID vocabulary mismatch quantified.
3. Strong popularity canary with permutation controls and analytic chance.
4. Negative content and graph evidence under a fixed budget.
5. Reproducible Base R GraphSAGE and per-disease uncertainty.

## Methods

- Data sources and licenses.
- Entity harmonization; MeSH primary; DOID sensitivity; 64.5% distinct /
  89.4% record coverage.
- Human review and targeted second review; do **not** call it full double
  curation of all strings.
- Split construction and audits (A1–A15/A6b); 10 repeats.
- Candidate ranking: same type, known positives filtered, average rank ties,
  random-ranking MRR.
- Popularity, content, matrix completion, GraphSAGE.
- Fixed-budget gate; disease-heldout validation; no test tuning.
- Bootstrap over diseases; paired CI.

## Results tables

### Table 1 — Data and mapping

- 44,273 pairs; 40,345 main MeSH; 27,903 evidence-filtered.
- 2,723 strings: 1,756 mapped (64.5%), 330 ambiguous, 637 unmapped.
- DOID record coverage 89.4%.

### Table 2 — Splits

11 families, all audits pass; 10 repeats for partition splits.

### Table 3 — Popularity canary (corrected tie rule)

Common random test, 4,185 pairs / 599 diseases:

| Control | Macro MRR | Hits@10 |
|---|---:|---:|
| warm full | 0.0942 | 0.1983 |
| warm size-matched | 0.0803 | 0.1744 |
| warm size+class-matched | 0.0895 | 0.1788 |
| disease-cold | 0.1015 | 0.1916 |

Analytic chance MRR ~0.0056.

### Table 4 — Content baseline (disease-heldout, single fold)

| Type | Content MRR | Type-matched popularity |
|---|---:|---:|
| miRNA | 0.1049 | 0.1062 |
| lncRNA | 0.1057 | 0.1054 |
| circRNA | 0.0094 | 0.0295 |

### Table 5 — Matrix completion

| Variant | Split | Coverage | MRR |
|---|---|---:|---:|
| rank 1 | random warm | 98.1% | 0.1024 |
| rank 1 | disease-cold | 0% | unsupported |

### Table 6 — GraphSAGE/MLP

| Model | Test MRR | Popularity | Difference | 95% CI |
|---|---:|---:|---:|---|
| Base R GraphSAGE | 0.10094 | 0.10144 | −0.00049 | [−0.01756, +0.01573] |

CI includes 0: no graph advantage.

## Figures

1. Leakage-free split design and audit axes.
2. Mapping coverage and HMDD–DOID mismatch.
3. Popularity canary and permutation null.
4. Content vs type-matched popularity.
5. Matrix completion coverage and cold failure.
6. GraphSAGE per-disease differences with CI.

## Limitations

- DOID 64.5% distinct; MeSH primary.
- Human review is full for A but targeted for B; not full double curation.
- One graph architecture, one split, one seed; fixed-budget negative result.
- circRNA has host-gene features, not sequence.
- No wet-lab validation.

## What not to claim

- SOTA;
- graph models generally fail;
- content recovery;
- 85% DOID;
- full double curation.

## Cover letter

Emphasize benchmark rigor, reproducibility, and the negative content/graph
findings. Do not pitch a new model. Offer the archive and code.
