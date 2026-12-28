# Human review QC — round 1 (reviewer A)

**Date:** 2026-11-10  
**Reviewer:** MOHAMMAD SHAHINUR KARIM  
**Second reviewer:** not complete.  
**Status:** reviewer A has completed and reconciled 5 of 7 sheets. v1.1 is **not** frozen.

## Completion

| Sheet | Done |
|---|---:|
| precision_99 | 99 / 99 |
| blockers_16 | 16 / 16 |
| cancer_55 | 55 / 55 |
| mapped_757 | 757 / 757 |
| unmapped_208 | 208 / 208 |
| tail_919 | 919 / 919 |
| auto_839 | 839 / 839 |

## Human precision

On the 99 auto-exact stratum:

- Human DOID equals the v1 auto-exact DOID on **97/99**.
- Precision: **98.0%**.
- Wilson 95% CI: **92.9–99.4%**.
- The two non-matches are `Insulin Resistance` and `Osteochondromatosis`,
  both confirmed ambiguous.

This is **single-reviewer human precision**, not double curation. Output:
`data/processed/precision_99_human.json`.

## Mapping changes vs v1

- **4 / 757** rows are now ambiguous rather than mapped:
  Chagas Cardiomyopathy, Colonic Neoplasms, Mycobacterium Infections
  Nontuberculous, Myeloproliferative Disorders.
- **27 / 208** previously unmapped/ambiguous rows are newly mapped.
- **180 / 208** are ambiguous; 1 is unmapped.

This is a much smaller revision than the first pass and is now internally
consistent. v1.1 is still required if the human labels replace v1.

## Cancer labels

Human labels:

| Label | Count |
|---|---:|
| cancer | 3 |
| not_cancer | 45 |
| not_applicable | 7 |

The 3 cancers are Primary Myelofibrosis, Mesothelioma (DOID:1790), and Essential
Thrombocythemia. The predisposition syndromes were correctly returned to
`not_cancer` in the QC sheet.

Open expert question: Myelodysplastic Syndromes and Myeloproliferative Disorders
are `not_applicable` in the human labels. Both are clonal myeloid neoplasms; a
hematopathologist should confirm whether the study's cancer endpoint excludes
them by design. This is a definition choice, not a data bug.

## QC reconciliation

`data/curation/human_review_qc_round1.csv` is filled:

- 7 cross-sheet conflicts resolved to ambiguous;
- 10 predisposition syndromes corrected to not_cancer;
- relation codes normalized; two tail rows use `s` (Diffuse Malignant Peritoneal Mesothelioma, Digestive System Diseases) and need `synonym`;
- Mesothelioma corrected to DOID:1790.

No cross-sheet decision conflicts remain.

## What is still needed for a final human review

1. Review the 168-row `auto_839_sample20.csv` (recommended), or all 839 if
   claiming full human review.
2. Complete reviewer B on a targeted subset (recommended), or report single
   human review (not double curation).
3. Complete reviewer B on a targeted subset (recommended), or report single
   human review (not double curation).
4. If human labels replace v1, rebuild **v1.1** and state changes were not
   result-driven.

## Tail result

The tail is complete: **162 mapped**, **574 unmapped**, **183 ambiguous**.
Two rows use relation code `s`; normalize to `synonym` before merge.

## Current release status

v1.0-provisional remains the hash-pinned release. No v1.1 has been created. The
canary/baselines remain paused until the human label policy is final.

## Files

- `data/curation/human_review_return/reviewer_A/`
- `data/curation/human_review_qc_round1.csv`
- `data/processed/precision_99_human.json`

## Auto_839 sample audit (168 rows)

The 20% sample is complete:

| Decision | Rows |
|---|---:|
| mapped | 164 |
| unmapped | 3 |
| ambiguous | 1 |

Against the v1 auto-exact DOID:

- correct: **162 / 168 = 96.4%**
- errors: **6 / 168 = 3.6%**
- Wilson 95% CI for precision: **92.4–98.4%**

Errors:

| String | v1 DOID | Human |
|---|---|---|
| Hernia | DOID:1283 enterocele | unmapped |
| Hepatitis, Chronic | DOID:2237 hepatitis (broader) | unmapped |
| Aneurysm | DOID:178 vascular disease (broader) | unmapped |
| Coronavirus Infections | DOID:0080642 MERS | DOID:0080599 coronavirus infectious disease |
| Hydatidiform Mole | DOID:3590 gestational trophoblastic neoplasm | ambiguous |
| Respiratory Insufficiency | DOID:11650 bronchopulmonary dysplasia | DOID:11162 respiratory failure |

This is a material error rate, above the pre-set 2-error rule. The auto-839 pool
is **not** reliable enough to leave unverified. Full 839 review is now recommended
if auto mappings remain in the primary analysis.


## Full auto_839 audit (839 rows)

The full auto pool is complete:

| Decision | Rows |
|---|---:|
| mapped | 813 |
| unmapped | 20 |
| ambiguous | 6 |

Against v1 auto-exact:

- correct: **807 / 839 = 96.2%**
- errors: **32 / 839 = 3.8%**
- Wilson 95% CI for precision: **94.7–97.3%**
- Error types: 20 unmapped, 6 ambiguous, 6 wrong mapped DOID.

The 168-row sample matches the full file exactly (0 decision/DOID/relation
differences).

### Metadata issues to fix

- Five `ambiguous` rows put candidate DOIDs in `human_doid` separated by `|`.
  For ambiguous rows, `human_doid` must be blank; keep the candidates in
  `human_notes`.
  - Genital Neoplasms, Female
  - Ileal Neoplasms
  - Intestinal Neoplasms
  - Maxillary Sinus Neoplasms
  - Vulvar Neoplasms
- `reviewer_id` is `MOHAMMAD SHAHINUR KARIM` on all 839 rows. Per-row
  attribution to three humans is not recoverable from the file. Assert one
  recorded reviewer ID, not three independent reviewers. Human kappa is
  between two recorded humans: Karim (A) and Moinul Islam (B).
- `reviewed_at` was `11/11/26`; normalized to `2026-11-11`.
