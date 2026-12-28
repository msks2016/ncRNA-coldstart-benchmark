# Human double-curation plan (v1.0-provisional)

## Status

At v1 freeze, human double-curation is **0%**. This is a recorded deviation, not
a hidden assumption. All results from v1.0 are provisional and AI-assisted.

## Two review pools

1. **965-review mapped strings:** 757 rows in
   `data/curation/mapped_double_curation_757.csv`.
2. **Tail:** 200 stratified strings in
   `data/curation/tail_sample_200_v1.csv`.

The two pools must be reviewed separately. Do not pool their precision estimates.

## Independence

- The reviewer works from the raw string and the ontology, not from model scores,
  canary outputs, or split performance.
- Do not show the AI reviewer’s rationale before the independent decision.
- Record disagreements; do not silently overwrite them.

## Columns for the 757-row sheet

| Column | Values |
|---|---|
| `human_decision` | `confirm`, `correct`, `reject`, `ambiguous` |
| `human_doid` | DOID if correcting |
| `human_relation` | `exact`, `broader`, `narrower` |
| `human_notes` | one-line rationale |
| `reviewer_id` | reviewer ID |
| `reviewed_at` | `YYYY-MM-DD` |

Definitions:

- `confirm`: AI DOID is acceptable.
- `correct`: replace with `human_doid`.
- `reject`: no valid DOID; set `human_doid` blank.
- `ambiguous`: two or more defensible DOIDs; do not guess.

## Agreement

For a second curator on a subset, compute:

- raw agreement;
- Cohen's kappa on `confirm/correct/reject`;
- disagreement list with reasons.

Do not report kappa until both curators have independent labels.

## Precision reporting

- **965 auto-exact stratum:** 98.0% (95% CI 92.9–99.4%) on 99 strings; this is
  the AI-assisted auto-exact estimate, not human-confirmed.
- **Tail:** `correct / reviewed` on 200 strings; concept-level acceptance.
- **After human review:** recompute both pools on human labels and report
  separately.

## Versioning

If any mapping changes:

1. issue **v1.1**;
2. record the change list;
3. state that changes were **not result-driven**;
4. rerun audits, hashes, and splits.

## Order

1. Canary on v1.0-provisional (machinery only).
2. Complete the 757-row review and the 200-string tail review.
3. Issue v1.1 if needed.
4. Only then run baselines.
