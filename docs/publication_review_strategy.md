# Publication review strategy — honest recommendation

**Date:** 2026-11-10  
**Question:** one human + AI, or a second human? Is tail_919 / auto_839 worth it?

## Bottom line

For an SCI-indexed methods/benchmark paper, **one human + AI is defensible only if
the AI is disclosed and the human review covers every label used in the primary
analysis**. It is not “double curation,” and reviewers may still question it.

I recommend:

1. **Finish `tail_919`** — it is not optional if macro AUROC is a headline.
2. **Do a targeted second-human review**, not necessarily all 2,723 rows.
3. Use **`auto_839`** as a stratified sample (20%) or review it fully only if you
   want to claim full human review of the entire dataset.
4. Rebuild **v1.1** and re-run audits before models.

This is a stronger paper than “one human + AI, go now,” at a fraction of the cost
of full double curation.

## Why tail_919 matters

In `disease_heldout` v1 test:

| Mapping status | Test pairs | Test diseases |
|---|---:|---:|
| reviewed_mapped | 164,440 | 433 |
| auto | 84,140 | 458 |
| review (tail) | 5,320 | **304** |
| reviewed_unmapped | 25,320 | 152 |

The 919 tail strings cover **304 / 1,347 test diseases (22.6%)**. The primary
metric is per-disease macro AUROC, so rare diseases in the tail are weighted
equally with common diseases. Record coverage understates their influence.

**Verdict:** finish `tail_919` before submission. It is the highest-value
remaining human task.

## Auto_839 update (2026-11-11)

The 20% sample has been reviewed. It found **6 errors in 168 rows = 3.6%**
(Wilson 95% CI 1.6–7.6% error; precision 92.4–98.4%).

The errors are material: Hernia mapped to enterocele, Coronavirus Infections
mapped to MERS, Respiratory Insufficiency mapped to bronchopulmonary dysplasia,
plus broader-parent errors. The auto pool is **not** reliable enough to leave
unverified.

**Revised recommendation:** review all 839 auto rows if they remain in the primary
analysis. A 20% sample is no longer sufficient for a clean claim.

## Why a second human matters

The first human review already changed:

- 4 / 757 mappings to ambiguous;
- 27 / 208 previously unmapped rows to mapped;
- cancer labels: 13 → 3 after correction.

Those are material changes. A second reviewer adds:

- Cohen’s kappa on the primary mapping;
- independent adjudication of the 4 remaining ambiguities;
- a check on the 3 cancer positives and the 7 `not_applicable` labels;
- credibility against the “single annotator” criticism.

A **full second review of 2,723 rows** is gold-standard but roughly doubles the
60–90 h burden. It is not necessary for every SCI journal, but it is the strongest.

## Recommended second-review subset

About **350 rows**, 8–12 h:

- all 99 precision rows;
- all 55 cancer rows;
- all 16 blocker rows;
- all 4 remaining 757 ambiguities;
- 10% random of `mapped_757` (76);
- 10% random of `unmapped_208` (21);
- 10% random of `tail_919` (92);
- 10% random of `auto_839` (84).

This gives a defensible kappa and catches systematic errors without full double
curation.

## Decision table

| Strategy | Effort | Strength | Recommendation |
|---|---:|---|---|
| One human + AI, submit now | 0 h extra | Weak on “single annotator” and tail | Not recommended |
| One human + tail_919 | 20–30 h | Much better macro coverage | Minimum |
| One human + tail_919 + targeted second reviewer | 30–40 h | Good SCI methods paper | **Recommended** |
| Full double curation all 2,723 | 60–90 h extra | Strongest | If time and budget allow |

## Targeted reviewer package

`exports/second_reviewer_targeted.zip` contains the 7 blind reviewer-B sheets
(443 rows, ~350 unique strings) and `README_B.md`.

## Step-by-step next actions

1. Finish `tail_919.csv` (919 rows).
2. Review all 839 rows of `auto_839.csv`. The 20% sample found 6 errors, so the
   sample is not sufficient for a clean claim.
3. Recruit reviewer B for the targeted subset (~350 rows).
4. Reconcile disagreements in a QC sheet; compute Cohen’s kappa.
5. Merge human labels into **v1.1**; normalize relation codes; use DOID:1790 for
   Mesothelioma; treat the 4 remaining ambiguities as ambiguous/excluded from
   DOID.
6. Rebuild entities, tiers, and splits; re-run audits.
7. Recompute human precision; update the manuscript wording.
8. Then run content baselines and graph models.

## Manuscript wording

If only one human:

> “A single human curator reviewed the mappings; a second curator independently
> reviewed a targeted subset. AI-assisted candidate generation is disclosed.”

If reviewer B completes the targeted subset:

> “Two human curators independently reviewed the primary mapping set and a
> stratified subset; disagreements were adjudicated.”

Do not write “double-curated” unless two humans reviewed all rows used in the
claim.

## Deadline

The existing cutoff is **2026-11-23 00:00 Asia/Shanghai**. If the tail and targeted
second review are not complete by then, proceed with v1.0-provisional and state
the limitation, but do not claim full human review.
