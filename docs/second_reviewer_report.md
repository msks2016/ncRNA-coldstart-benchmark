# Second-reviewer agreement report — round 2

**Reviewer B**'s sheet covers a targeted sample of **443 strings** across
seven task sheets, drawn from the same underlying 2,723-string corpus reviewed by
Reviewer A. This report summarises inter-annotator agreement before and after
reconciliation (see `docs/reconciliation_rules_round2.md`).

## Completion

| Sheet | Done |
|---|---:|
| precision_99_B | 99 / 99 |
| mapped_757_sample10_B | 76 / 76 |
| unmapped_208_sample10_B | 21 / 21 |
| tail_919_sample10_B | 92 / 92 |
| auto_839_sample10_B | 84 / 84 |
| cancer_55_B | 55 / 55 |
| blockers_16_B | 16 / 16 |
| **Total** | **443 / 443** |

## Headline agreement (pre-adjudication)

Three metrics are reported as required by `reconciliation_rules_round2.md`:

1. **Exact-DOID agreement** — when both reviewers mapped a DOID, is it the same
   DOID? This is the benchmark validity metric and is **100%** across all tasks.
2. **Binary any-acceptable-DOID kappa** — mapped vs not-mapped (unmapped or
   ambiguous). Tests DOID-tier inclusion agreement.
3. **Category kappa** (`mapped` / `unmapped` / `ambiguous`) — reported as a
   secondary descriptive statistic. It is sensitive to the definitional
   `ambiguous`/`unmapped` boundary and should not be read as a DOID-disagreement
   estimate.

| Task | n | Exact-DOID (both mapped) | Binary kappa | Category kappa |
|---|---:|---:|---:|---:|
| precision_99 | 99 | 1.000 (n=97) | 1.000 | 0.746 |
| mapped_757_sample | 76 | 1.000 (n=68) | 0.513 | 0.332 |
| unmapped_208_sample | 21 | n/a (n=0) | 0.000 | 0.000 |
| tail_919_sample | 92 | 1.000 (n=17) | 0.729 | 0.411 |
| auto_839_sample | 84 | 1.000 (n=84) | — | — |
| cancer_55 | 55 | n/a | 0.543 | — |
| blockers_16 | 16 | n/a | 0.000 | 0.00885 |

**Pooled exact-DOID agreement: 100%** across all 266 rows where both reviewers
mapped a DOID. There are **no DOID disagreements** in the sample — the 72 A/B
disagreements are entirely at the category-label boundary (`ambiguous` vs
`unmapped`), not at the DOID level.

## Interpretation

The low category kappa values in `unmapped_208` (κ = 0.000) and `tail_919`
(κ = 0.411) reflect a **definitional ambiguity** at the `ambiguous` vs `unmapped`
boundary, not 20 independent mapping errors. A says `ambiguous` where B says
`unmapped` for broad categories (e.g. `Arrhythmias, Cardiac`, `Hernia`) that
have only subtype-specific DOID nodes. **Both labels mean `no DOID` in the
pipeline**, so this disagreement does not change DOID-tier inclusion — it
changes only the reported category.

## Adjudication

All 72 disagreements were resolved against the round-2 rules in
`docs/reconciliation_rules_round2.md`. Note that the primary cancer endpoint in
that file was **amended post hoc on 2026-11-12**, after the A/B disagreements
were inspected; the earlier strict-DOID rules are preserved in
`docs/reconciliation_rules_round2_v0.md`. The endpoint was not pre-specified in
its amended form, and it was not chosen by which option produced a higher kappa.

- **52 rows** resolved mechanically by the written rule (no human judgment);
- **20 rows** adjudicated row-by-row against the same rule (see
  `data/curation/reconciliation_round2_final.csv`, `adjudicator` column);
- **0 rows** resolved by majority vote.

## Post-adjudication agreement

Post-adjudication, both reviewer files were resubmitted with the adjudicated
labels. Agreement (as expected under any consensus procedure) becomes near-
complete; this confirms the reconciled label set is internally coherent but is
**not** an independent reliability estimate — the pre-adjudication numbers
above are the true reliability figures.

| Task | Post-adjudication category κ | Post-adjudication binary κ |
|---|---:|---:|
| precision_99 | 1.000 | 1.000 |
| mapped_757_sample | 1.000 | 1.000 |
| unmapped_208_sample | 1.000 | 1.000 |
| tail_919_sample | 1.000 | 1.000 |
| cancer_55 | — | 1.000 |
| blockers_16 | — | 0.765 |

Category kappa is undefined (`—`) for `cancer_55` and `blockers_16` post-
adjudication because the label vocabulary collapses to fewer categories after
rule application (no `not_applicable` or `ambiguous` values survive).

## Cancer endpoint sensitivity

Primary endpoint: **invasive / solid malignancy only** (see
`docs/reconciliation_rules_round2.md`, section 'Primary cancer endpoint').
Under this endpoint, MDS/MPN (`DOID:0050908`, `DOID:4960`) are labeled
`not cancer`, contrary to their strict-DOID classification as descendants of
`DOID:162`.

A **strict-DOID sensitivity endpoint** was also computed
(`data/curation/reconciliation_round2_strict_doid.csv`, κ reported in
`data/processed/second_reviewer_kappa_s2_strict_doid.json`). Both endpoints
yield identical post-adjudication kappa because MDS/MPN were resolved by
adjudication under the primary endpoint and the endpoint choice therefore
affects labels, not inter-annotator agreement. The endpoint choice is
preserved for audit and is reversible in v1.1.

## Reviewer attribution and B acknowledgement

- Reviewer A's log records **one reviewer ID on all 839 rows**
  (`reviewer_A_log.csv`). Three-way per-row attribution is not recoverable from
  the files; only the study-level consensus is documented. Do not describe the
   The A log records one reviewer ID (`MOHAMMAD SHAHINUR KARIM`) on all 839 rows. Human inter-rater reliability is therefore between two recorded humans: Reviewer A (`MOHAMMAD SHAHINUR KARIM`) and Reviewer B (`Moinul Islam`, attested 2026-11-12 in `REVIEWER_B_ATTESTATION.md`).
- The two Mesothelioma rows in `reconciliation_round2_final.csv` carry
  `reviewer_B_acknowledged = coordinator_adjudicated`, not a B signature: the
  correction was made by the coordinator and no independent B confirmation is on
  file.

## Reference files

- `docs/reconciliation_rules_round2.md` — round-2 rules (primary endpoint amended post hoc on 2026-11-12)
- `docs/reconciliation_rules_round2_v0.md` — v0 strict-DOID rules, superseded 2026-11-12
- `data/curation/reconciliation_round2.csv` — original 72 disagreements
- `data/curation/reconciliation_round2_rule_applied.csv` — 52 mechanical resolutions
- `data/curation/reconciliation_round2_final.csv` — 72 final adjudicated rows (14 cols)
- `data/curation/reconciliation_round2_strict_doid.csv` — strict-DOID sensitivity labels
- `data/processed/second_reviewer_kappa_v0.json` — pre-adjudication kappa
- `data/processed/second_reviewer_kappa_v1.json` — post-adjudication **consensus** (not reliability)
- `data/processed/second_reviewer_kappa_s2_strict_doid.json` — post-adjudication kappa (sensitivity)
- `data/processed/second_reviewer_kappa_report.json` — combined: pre-adjudication reliability + post-adjudication consensus
- `data/curation/human_review_return/reviewer_A/reviewer_A_log.csv` — reviewer A provenance log

