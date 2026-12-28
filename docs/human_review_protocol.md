# Human review protocol — replace AI-assisted labels

## Goal

Produce **human labels** for the mapping and cancer tasks, independent of the AI
suggestions, then compare the two sets after the human review is complete.

A single human reviewer is **single human review**. Two independent humans are
**double curation**. An AI reviewer is not a human second curator.

## 0. Package

Prefer the packaged copy:

```text
exports/human_review_package_v1.zip
```

Its SHA-256 is in `exports/human_review_package_v1.zip.sha256`. It contains the
blinded sheets, this protocol, and the validators.

## 1. Use the blinded sheets only

Do **not** open the AI suggestion columns while reviewing. Use:

```text
data/curation/blind/
├── precision_99.csv     99
├── mapped_757.csv       757
├── unmapped_208.csv     208
├── tail_919.csv         919
├── auto_839.csv         839
└── auto_839_sample20.csv 168 (20% independent sample)
├── cancer_55.csv         55
└── blockers_16.csv       16
```

These cover:

- 757 + 208 + 919 + 839 = **2,723 unique strings** (the full dataset);
- `precision_99` is a subset of the 757, not additional rows;
- `cancer_55` and `blockers_16` are cross-cutting subsets, not additional rows.

The AI-assisted versions are separate and must not be used as the primary labels.

## 2. Copy the sheets to a return folder

```bash
mkdir -p data/curation/human_review_return
cp data/curation/blind/*.csv data/curation/human_review_return/
```

For two reviewers:

```text
data/curation/human_review_return/reviewer_A/
data/curation/human_review_return/reviewer_B/
```

Each reviewer gets an identical copy. Do not share completed labels until both
are finished.

## 3. Fill every row

For each row:

- `reviewer_id`: your initials/ID (different for A and B);
- `reviewed_at`: `YYYY-MM-DD`;
- `human_decision`: allowed value for that sheet;
- DOID/concept fields only when the decision requires them;
- a one-line note when you reject or correct.

Do not reorder columns. Save as UTF-8 CSV.

### Sheet-specific decisions

| Sheet | `human_decision` values | Notes |
|---|---|---|
| `precision_99.csv` | `correct`, `incorrect`, `ambiguous` | `human_doid` optional |
| `mapped_757.csv` | `confirm`, `correct`, `reject`, `ambiguous` | `human_doid` required for `correct` |
| `unmapped_208.csv` | `mapped`, `unmapped`, `ambiguous` | `human_doid` required for `mapped` |
| `tail_919.csv` | `mapped`, `unmapped`, `ambiguous` | independent mapping; `mapped` = acceptable DOID exists |
| `auto_839.csv` | `mapped`, `unmapped`, `ambiguous` | independent mapping; see note below |
| `cancer_55.csv` | `confirm`, `correct`, `reject`, `ambiguous` | `human_cancer_label` required |
| `blockers_16.csv` | `mapped`, `unmapped`, `ambiguous`, `keep_mapping` | `human_doid` for mapped/keep |

## 4. Review order

1. `precision_99.csv` — fastest route to human precision.
2. `blockers_16.csv` — the 17 decisions.
3. `cancer_55.csv` — cancer labels.
4. `mapped_757.csv` — the 965 mapped pool.
5. `unmapped_208.csv` — rejected/ambiguous pool.
6. `tail_919.csv` — full tail, independent mapping.
7. `auto_839_sample20.csv` — 168-row independent sample (recommended), or
   `auto_839.csv` full if claiming full human review.

If time is limited, the minimum publication-grade set is:

- 99 precision rows;
- 55 cancer rows;
- 16 blocker rows;
- 757 mapped rows.

That supports human precision and human mapping review for the 965 pool, but not
a claim that all 2,723 strings were human-reviewed.

## 5. Resources

- DOID ontology: https://www.ebi.ac.uk/ols4/ontologies/doid
- DOID browser: https://disease-ontology.org/
- MeSH Browser: https://meshb.nlm.nih.gov/
- HMDD: http://www.cuilab.cn/hmdd
- LncRNADisease: http://www.rnanut.net/lncrnadisease/
- CircR2Disease: https://github.com/bioinforlab/CircR2Disease-v2.0
- PubMed: https://pubmed.ncbi.nlm.nih.gov/
- Spreadsheet: Excel, Numbers, or LibreOffice.

Use exact name/synonym search first. Use the hierarchy only to decide broader vs
narrower. Do not force a mapping from a weak fuzzy match.

## 6. Time estimate

Single reviewer, approximate:

| Sheet | Rows | Time |
|---|---:|---:|
| `precision_99` | 99 | 2–3 h |
| `mapped_757` | 757 | 15–25 h |
| `unmapped_208` | 208 | 4–6 h |
| `tail_919` | 919 | 20–30 h |
| `auto_839` | 839 | 15–25 h |
| `auto_839_sample20` | 168 | 3–5 h |
| `cancer_55` | 55 | 2–3 h |
| `blockers_16` | 16 | 1 h |

Full 2,723-string single review: roughly **60–90 h**. Double curation doubles it.
The 99-row human precision sheet is the highest-value first step.

## 7. Validate and return

After copying completed files to `data/curation/human_review_return/`:

```bash
.venv/bin/python scripts/check_review_completion.py --dir data/curation/human_review_return
```

For the 168-row auto sample:

```bash
.venv/bin/python scripts/check_auto_sample.py
```

For the 99-row precision:

```bash
.venv/bin/python scripts/precision_human_99.py --sheet data/curation/human_review_return/precision_99.csv
```

Return these files:

1. `precision_99.csv`
2. `mapped_757.csv`
3. `unmapped_208.csv`
4. `tail_919.csv`
5. `auto_839_sample20.csv` (or `auto_839.csv` if full)
6. `cancer_55.csv`
7. `blockers_16.csv`
8. For double curation: the same seven files from reviewer B.
9. A short review log with start/end dates, reviewer IDs, and any exclusions.

## 8. Comparison after review

After all human labels are in, I will compute:

- human precision on 99;
- human vs AI agreement;
- Cohen’s kappa for two human reviewers;
- disagreement list by type (exact, broader, narrower, unmapped, ambiguous);
- whether any mapping changes require **v1.1**.

No comparison will be run before the human labels are complete.

## 9. AI disclosure

If the final reported labels are human labels produced from the blinded sheets,
the Results can describe them as human review. Methods should still disclose any
AI-assisted candidate generation or prior review that shaped the dataset,
according to the journal’s policy. Do not claim “no AI involvement” if AI-assisted
work influenced the candidate list.

The safest formulation is:

> “Candidate mappings were generated with an AI-assisted curation workflow and
> then independently reviewed by human curators from the raw disease strings;
> all results in this paper use the human-reviewed labels.”

That is accurate and does not call AI output human precision.
