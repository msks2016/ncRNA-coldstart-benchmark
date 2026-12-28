# Tail human double-curation plan (v1.0-provisional)

## Why the tail matters

The 965 review covered 95% of records but left 919 strings unreviewed. Those
strings are only **1,716 records (2.5%)**, but the primary metric is per-disease
macro AUROC: every held-out disease counts equally, and rare diseases dominate
the held-out disease list. Tail errors can move the headline metric much more
than record coverage suggests.

## Sample

- Population: 919 strings with `review_status=review` in v1.0.
- Sample: **200 strings**, fixed seed `20261108`.
- Stratification: concept type (MESH/LOCAL) × record-count bin (1, 2–4, 5–10, 11+) × source group (HMDD, LncRNADisease, CircR2Disease, multi).
- File: `data/curation/tail_sample_200_v1.csv`.
- Summary: `data/processed/tail_sample_200_summary.json`.

## Review must be blind

Do not open model results, canary outputs, or split performance before completing
this review. The goal is mapping quality, not confirming a model story.

## Decisions

Fill:

| Column | Values |
|---|---|
| `review_decision` | `correct`, `incorrect`, `unmapped`, `ambiguous` |
| `review_concept` | corrected concept ID if the v1 concept is wrong |
| `review_doid` | DOID if the reviewer finds one |
| `review_relation` | `exact`, `broader`, `narrower` |
| `review_notes` | one-line rationale |
| `reviewer_id` | reviewer ID |
| `reviewed_at` | `YYYY-MM-DD` |

Definitions:

- `correct`: the v1 concept (MESH or LOCAL) is acceptable for the raw string.
- `incorrect`: the v1 concept is wrong; provide a correction.
- `unmapped`: no suitable concept exists.
- `ambiguous`: two or more defensible concepts; do not guess.

## Precision definitions

Report the two pools separately; they answer different questions.

1. **965-review precision**: 97/99 correct auto-exact matches outside the top 100,
   **98.0%** (Wilson 95% CI 92.9–99.4%). This is a DOID auto-exact stratum, not
   the whole 965 pool.
2. **Tail precision**: `correct / reviewed` on the 200 tail strings. This is a
   concept-level acceptance rate, not a DOID auto-exact precision. Do not pool it
   with the 98.0% figure.

Also report:

- incorrect count and examples;
- unmapped/ambiguous counts;
- newly found DOIDs among tail strings;
- record-weighted and string-weighted results separately.

## Validation

When complete:

```bash
.venv/bin/python scripts/validate_tail_sample.py
```

Then merge only after the analysis plan is hashed and the canary protocol is fixed.
