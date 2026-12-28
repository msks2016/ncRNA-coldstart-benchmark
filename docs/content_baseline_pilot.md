# Content baseline pilot — 2026-11-12

**Split:** v1.1 `disease_heldout`, repeat 0 / fold 0.  
**Train positives:** 16,743.  
**Test positives:** 5,580 across 269 diseases.  
**Ranking:** same-type candidates, other known positives filtered; no test negatives.

## Results

| Model | Macro MRR | Hits@10 | Hits@50 | Percentile |
|---|---:|---:|---:|---:|
| popularity (ncRNA degree) | 0.3072 | 0.2830 | 0.5047 | 0.8812 |
| content, logistic (ontology/name/degree) | 0.3138 | 0.2890 | 0.5185 | 0.8829 |
| content, GBDT | 0.2466 | 0.2197 | 0.4523 | 0.8920 |
| content + family, logistic | 0.2548 | 0.2636 | 0.5238 | 0.8894 |
| content + family + sequence k-mers, logistic | 0.2204 | 0.2602 | 0.5006 | 0.8787 |

## Interpretation

Adding 83 sequence k-mer/GC features without feature selection **worsened** MRR
(0.220 vs 0.314). This is a regularization/feature-selection problem, not evidence
that sequence is useless. Type-specific models and regularized feature selection
are required before concluding.

- The current content model is **+0.007 MRR** over popularity at best.
- The GBDT and family-feature variants are worse on top-k.
- This does **not** support H2 (“content recovers most performance”) with the current feature set.
- Single fold, no type-specific model, no feature selection/hyperparameter tuning. It is a warning, not a final result.

## Why the features are weak

- Sequence features are present only as an 83-dim k-mer block; they are not yet type-specific or regularized.
- miRNA family is available for only 1,468 of 2,814 miRNAs.
- lncRNA/circRNA family fields are empty.
- Disease representation is MeSH tree/name Jaccard, not a learned semantic embedding.
- ncRNA degree dominates and is itself a strong popularity baseline.

## Required next features

- miRNA mature sequence k-mers and seed family (miRBase: 1,078/1,468 IDs map).
- lncRNA sequence or gene-level features (Ensembl/GENCODE).
- circRNA sequence or host-gene features (circBase/CircR2Disease, licensing permitting).
- disease ontology embeddings and neighbor-weighted collaborative features.
- type-specific models (miRNA / lncRNA / circRNA).

## Decision rule

If content still does not beat popularity after the feature upgrade, reframe the paper as a negative/benchmark result and do not claim H2.

## Type-specific pilots (single fold, logistic)

| Type | Test pairs | Diseases | Content MRR | Popularity MRR | Content Hits@10 | Popularity Hits@10 |
|---|---:|---:|---:|---:|---:|---:|
| miRNA | 4,010 | 262 | 0.1049 | 0.1062 | 0.2102 | 0.2061 |
| lncRNA | 968 | 40 | 0.1057 | 0.1054 | 0.3236 | 0.3246 |
| circRNA | 602 | 29 | 0.0094 | 0.0295 | 0.0097 | 0.0398 |

No type shows a meaningful MRR gain over popularity. miRNA is slightly better on
Hits@10, lncRNA slightly better on MRR/percentile, circRNA clearly worse. These
are single-fold pilots with ~100 features and no feature selection; they are a
warning, not a final content result.

## Next model step

The next iteration must use:

- type-specific feature selection/PCA for sequence k-mers;
- stronger regularization or tree models with depth limits;
- gene-level and host-gene features for lncRNA/circRNA;
- validation-based hyperparameter tuning, never test;
- 10 repeats after the pilot stabilizes.

### Regularized variants (C=0.01)

| Type | Content MRR | Popularity MRR | Content percentile | Popularity percentile |
|---|---:|---:|---:|---:|
| miRNA | 0.1049 | 0.1062 | 0.8941 | 0.8916 |
| lncRNA | 0.1057 | 0.1054 | 0.7985 | 0.7550 |

Regularization removes the harmful overfitting but does not produce a meaningful
MRR gain. lncRNA percentile improves; miRNA is effectively at popularity. This
is still a negative content result, not a recovered signal.
