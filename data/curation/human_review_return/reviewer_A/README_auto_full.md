# Full auto_839 review

The 20% sample found **6 errors in 168 rows (3.6%)**. That is above the
pre-set 2-error rule, so review the full 839.

## Start from the prefilled file

I copied the 168 completed sample rows into:

```text
data/curation/human_review_return/reviewer_A/auto_839_prefilled.csv
```

- 839 total rows;
- 168 already filled from the sample;
- **671 remaining**.

Do not redo the 168 prefilled rows unless you disagree with them.

## Review the remaining 671

Use independent mapping, no v1 suggestions:

- `mapped` — acceptable DOID; fill `human_doid`
- `unmapped` — no suitable DOID
- `ambiguous` — multiple defensible DOIDs

Fill `human_relation`, `human_notes`, `reviewer_id`, `reviewed_at`.

## Save and validate

When all 839 rows are complete, save the file as:

```text
data/curation/human_review_return/reviewer_A/auto_839.csv
```

Then run:

```bash
.venv/bin/python scripts/check_review_completion.py \
  --dir data/curation/human_review_return/reviewer_A
```

`auto_839` should show 839 / 839.

## Time

- 671 remaining × 1–2 min/row ≈ **11–22 h**.
- The six known errors are in the sample audit; do not “fix” them by copying v1.
