# Split v1.0 freeze report

**Frozen:** 2026-11-08T14:51:29Z  
**Release label:** **v1.0-provisional (AI-assisted)**  
**Status:** hash-pinned provisional freeze; all 11 split families passed their audits, but this is **not** a validated benchmark.  
**Manifest:** `splits/v1.0/MANIFEST.json`  
**Index:** `splits/v1.0/SPLIT_INDEX_v1.csv`  
**Union-of-positives:** `splits/v1.0/UNION_OF_POSITIVES.json`  
**Release descriptor:** `data/processed/RELEASE_v1.json`  
**Archive:** `exports/coldstart_splits_v1.0-provisional-ai-assisted.tar.gz` (same bytes as `exports/coldstart_splits_v1.tar.gz`)  
**Archive hash:** recorded in `data/processed/RELEASE_v1.json` (docs are inside the archive, so the hash is kept outside).  
**Analysis plan:** `docs/analysis_plan_v1.md`  
**Analysis-plan SHA-256:** `efe2dc7a42a6366e765c72b66d84d9188147836c607ded3b0e0fdc5371b1820f`

## What changed from v0.1

- The 965-case review is merged.
- All 17 blocker decisions are applied: 2 mapped, 1 keep-mapping, 13 unmapped, 0 ambiguous.
- `Urologic Neoplasms` is `unmapped` + `not_applicable`.
- `Lymphomatoid Granulomatosis` keeps `DOID:0081307` and is `not_cancer`.
- `Mesothelioma` is `DOID:1790` malignant mesothelioma.
- No ambiguous mapping remains.

## Provisional status (pre-specified deviation)

- DOID distinct-string coverage is **58.7%**, below the original **85%** gate. The three-tier design replaced the single gate; this deviation is recorded before any model run.
- Human double-curation is **0%** at freeze. The 965 review and 17 blocker decisions are AI-assisted.
- Tail: **919 strings** are outside the 965 pool; a **200-string stratified sample** is in `data/curation/tail_sample_200_v1.csv`.
- Release label: **v1.0-provisional (AI-assisted)**. “Frozen” means hashes are pinned, not that the benchmark is validated.
- If human review changes mappings, issue **v1.1** and state that changes were not result-driven.

## Mapping

| Measure | Value |
|---|---:|
| Mapping rows | 2,723 |
| DOID rows | 1,598 |
| DOID distinct coverage | **58.7%** |
| DOID record coverage | **89.2%** |
| Concept types | MESH 1,851; DOID 338; LOCAL 534 |

The remaining 919 unreviewed strings retain v0 behaviour; they are outside the 965 review pool. The 965 review covered 95% of records, not 100% of strings.

## Tiers

| Tier | Pairs | Main pairs |
|---|---:|---:|
| Hybrid | 44,322 | — |
| MeSH | 40,338 | 27,922 |
| DOID | 38,305 | 26,636 |
| DOID strict | 35,642 | 24,562 |
| LOCAL | 1,398 | — |

Entities:

| Tier | Diseases | ncRNAs |
|---|---:|---:|
| MeSH main | 1,347 | 5,506 |
| DOID main | 1,120 | 5,709 |
| DOID strict main | 1,091 | 5,442 |

## Splits

All counts are **assignment rows across all folds and repeats**, not unique pairs.

| Split | Repeats | Train | Val | Test | Audit |
|---|---:|---:|---:|---:|---|
| degree_matched | 10 | 837,660 | 279,220 | 279,220 | pass |
| disease_closure | 10 | 637,056 | 150,930 | 150,930 | pass |
| disease_heldout | 10 | 837,660 | 279,220 | 279,220 | pass |
| doid_cancer_heldout | 10 | 487,126 | 164,440 | 164,440 | pass |
| doid_disease_closure | 10 | 595,050 | 91,620 | 91,620 | pass |
| doid_disease_closure_strict | 10 | 552,901 | 86,040 | 86,040 | pass |
| family_miRNA | 10 | 603,750 | 201,250 | 201,250 | pass |
| random | 10 | 195,460 | 41,880 | 41,880 | pass |
| temporal_2019 | 1 | 2,272 | 7,664 | 17,978 | pass |
| temporal_2020 | 1 | 9,936 | 7,480 | 10,498 | pass |
| temporal_2021 | 1 | 17,416 | 5,817 | 4,681 | pass |

Temporal splits are single-cutoff splits, not 10-repeat.

## Tier and closure check

`splits/v1.0/TIER_BYPASS_CHECK.json` shows:

- every MeSH split contains **MESH-only** disease IDs;
- every DOID split contains **DOID-only** disease IDs;
- no LOCAL or DOID-only pair enters a MeSH training set;
- cold-split test/validation group overlap is **0** for disease closure, disease held-out, and DOID cancer.

So the suspected MeSH closure bypass does **not** exist in the v1 tier tables. It would appear only if a model used the hybrid graph without filtering non-MeSH pairs.

## Hashes

Each split directory contains:

- `assignments.csv`
- `manifest.json`
- `audit.json`
- `union_of_positives.json`

The index records the assignment, audit, manifest, and union-of-positives SHA-256 for every split. The top-level manifest also hashes the v1 mapping, cancer table, blocker decisions, and association tables.

## Human expert flags

- `Lymphomatoid Granulomatosis` is provisionally `not_cancer` under the strict DOID definition (`DOID:0081307`). It is an EBV-driven B-cell lymphoproliferative disorder; grade 3 behaves as lymphoma. A hematopathology/oncology expert should confirm whether the main label stays `not_cancer`. If changed, issue v1.1.
- `Urologic Neoplasms` is unmapped + `not_applicable`; the broad label covers benign and malignant urinary-system nodes.
- `Mesothelioma` is `DOID:1790` malignant mesothelioma.

## What this freeze does not mean

- It is not a model result.
- It is not the global-ranking canary; that is next.
- It does not replace human double curation. The review is AI-assisted; a random subset still needs human sign-off before the paper claim.
- It does not claim that the 919 unreviewed strings are correct; they retain v0 behaviour.

## Next

1. Generate size-matched, class-matched, and disease-cold controls on v1.
2. Run the global-ranking popularity canary (Hits@k, MRR; no test-negative AUROC).
3. Run label permutation.
4. Only then run content baselines and graph models.
