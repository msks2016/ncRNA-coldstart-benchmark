# Precision wording for the manuscript

## Current state

The 98.0% estimate is **not human precision**. It is:

> AI-assisted review precision: 98.0% (97/99; Wilson 95% CI 92.9–99.4%) on the auto-exact stratum outside the top 100.

Do **not** label it “human precision” in the manuscript. That would be inaccurate:
the labels were produced by `dsh-ai-review-v1`, and human double-curation was 0%
at the v1.0-provisional freeze.

## Single-reviewer result (2026-11-10)

Reviewer A completed and reconciled the 99-row sheet:
- human DOID equals the v1 auto-exact DOID on **97/99 = 98.0%**;
- Wilson 95% CI **92.9–99.4%**;
- the two non-matches are `Insulin Resistance` and `Osteochondromatosis`, both
  confirmed ambiguous.

This is **single-reviewer human precision**, not double curation. Reviewer B has
not completed. Report it as single-reviewer unless reviewer B finishes.

## How to get human precision

The 99 strings are in:

```text
data/curation/precision_99_human_review.csv
```

Fill:

- `human_decision`: `correct`, `incorrect`, `ambiguous`
- `human_doid`: optional correction
- `human_notes`
- `reviewer_id`
- `reviewed_at`

Then run:

```bash
.venv/bin/python scripts/precision_human_99.py
```

The output is:

```text
data/processed/precision_99_human.json
```

Only then may the manuscript say:

> Human-verified precision: X% (k/99; Wilson 95% CI …).

## If human review is not complete by 2026-11-23

Proceed with v1.0-provisional, but keep the label:

> AI-assisted review precision.

State the limitation explicitly. Do not use “human precision.” A journal or
reviewer can reasonably ask for the human labels; without them the claim is not
supportable.

## Separate tail estimate

The 200-string tail sample is a different pool and a different estimand
(concept-level acceptance). Never pool it with the 98.0% auto-exact figure.
