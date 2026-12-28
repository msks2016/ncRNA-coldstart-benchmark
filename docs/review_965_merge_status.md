# Review 965 merge status

**Date:** 2026-11-08  
**Status:** approved corrections merged into a **v0.2 working mapping**, then all 17 blockers resolved and **v1.0-provisional (AI-assisted)** frozen. See `docs/v1_freeze_report.md` and `splits/v1.0/MANIFEST.json`.

> This page records the v0.2 merge stage. The final v1.0 numbers and hashes are in the v1 freeze report.

## Files received and verified

All review artifacts were located in the review bundle and copied under `data/curation/review_965/`; the two docs are under `docs/`. SHA-256 verification against `review_965_manifest.json`: all 8 files OK.

- `review_965_consolidated.csv` — 965 rows
- `cancer_label_adjudication_reviewed.csv` — 55 rows
- `review_965_changes.csv` — 131 changes
- `review_965_ambiguous.csv` — 15 unresolved mappings
- `review_sample_200_reviewed.csv`
- `mapping_precision_reviewed.json`
- `review_965_manifest.json`
- `review_965_report.md`
- `negative_policy_confirmation.md`

## Merge result

- Mapping file: `data/interim/disease_mapping_v0.2.csv`
- Review rows applied: 965
- Mapped: 757; ambiguous: 15; unmapped: 193
- DOID distinct coverage: **1,596 / 2,723 = 58.6%**
- DOID record coverage: **61,812 / 69,362 = 89.1%**
- Concept types: MESH 1,851; DOID 338; LOCAL 534
- `final_name`/DOID consistency: zero mismatches

Cancer labels: `data/curation/cancer_label_v0.2.csv`
- DOID_cancer: 5
- not_cancer: 48
- ambiguous: 2

## Still blocking split v1

15 ambiguous mappings:

- Laryngeal Neoplasms
- Insulin Resistance
- Skin Neoplasms
- Testicular Germ Cell Tumor
- Neoplasms
- Hypertension, Pregnancy-Induced
- Zika Virus Infection
- Ependymoma
- Astrocytoma
- Cushing Syndrome
- Urologic Neoplasms
- Neurosyphilis
- Heart Failure, Acute
- Osteochondromatosis
- Uterine Cervical Dysplasia

2 ambiguous cancer labels:

- Urologic Neoplasms
- Lymphomatoid Granulomatosis

## Precision result

- Auto-exact outside top 100: 99 reviewed; 97 correct; 2 ambiguous.
- Precision: **98.0%** (Wilson 95% CI 92.9–99.4%).
- Record-weighted error: **5.9%** (59/993), driven by `Insulin Resistance` (58 records).
- Errors: `Osteochondromatosis`, `Insulin Resistance`.

## Working manifest

`data/processed/MANIFEST_v0.2.json` hashes the v0.2 mapping, cancer table, merge report, precision recomputation, and review artifacts. It is **not** split v1.

## How to resolve the blockers

Step-by-step instructions: `docs/resolve_17_blockers.md`.  
Working sheet: `data/curation/v1_blockers_decision_sheet.csv`.  
Validator: `scripts/validate_blocker_decisions.py`.

## What is not done

- No `splits/v1.0/`
- No `exports/coldstart_splits_v1.tar.gz`
- No v1 hash freeze
- No v1 regeneration of tiers/entities/10-repeat splits

## Freeze order after the 17 decisions

1. Resolve the 15 mappings and 2 cancer labels in the review tables.
2. Re-run `scripts/merge_review_965.py`.
3. Rebuild association and entity tables.
4. Regenerate the three tiers and 10-repeat splits.
5. Re-run audits and negative control.
6. Hash every split, mapping, cancer table, and union-of-positives.
7. Write `splits/v1.0/MANIFEST.json` and `SPLIT_INDEX_v1.csv`.
8. Archive to `exports/coldstart_splits_v1.tar.gz`.
