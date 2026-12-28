# Reviewer B — targeted second review

Thank you for reviewing. This is an independent check of a disease-mapping
benchmark. Do not open the `reviewer_A` folder, the `v1_suggestion` columns, or
any model results until you finish.

## What you are reviewing

Seven CSV files in this folder. Each row is one disease string.

| File | Rows | Task |
|---|---:|---|
| `precision_99_B.csv` | 99 | Map the raw string to a DOID |
| `mapped_757_sample10_B.csv` | 76 | Map the raw string to a DOID |
| `unmapped_208_sample10_B.csv` | 21 | Map the raw string to a DOID |
| `tail_919_sample10_B.csv` | 92 | Map the raw string to a DOID |
| `auto_839_sample10_B.csv` | 84 | Map the raw string to a DOID |
| `cancer_55_B.csv` | 55 | Assign a cancer label to a given DOID |
| `blockers_16_B.csv` | 16 | Decide a mapping from candidate DOIDs |

Total: **443 rows**, about **350 unique strings** because some rows overlap
across tasks. Expect **12–15 hours**.

## Rules for mapping files

Use one of these values in `human_decision`:

- `mapped` — an acceptable DOID exists. Put it in `human_doid`.
- `unmapped` — no suitable DOID exists. Leave `human_doid` blank.
- `ambiguous` — two or more defensible DOIDs. Leave `human_doid` blank and
  write the candidates in `human_notes`.

If `mapped`, also fill:

- `human_relation`: `exact`, `broader`, `narrower`, or `synonym`
- `human_doid`

Do **not** use `correct` or `incorrect` in these five files.

## Rules for `cancer_55_B.csv`

You are given `final_doid`. Assign:

- `cancer` — a malignant neoplasm
- `not_cancer` — a benign, precancerous, hereditary syndrome, or non-neoplasm
- `not_applicable` — broad category or no single cancer status
- `ambiguous` — genuinely undecidable

Also fill `human_sensitivity_label` with `neoplasm` or `not_neoplasm`.

Do not label a hereditary **predisposition syndrome** as cancer. Examples:
Li-Fraumeni, NF1/NF2, VHL, tuberous sclerosis, FAP, HNPCC, MEN1, Birt-Hogg-Dube.

## Rules for `blockers_16_B.csv`

Use:

- `mapped` — choose a candidate DOID
- `keep_mapping` — keep the current DOID
- `unmapped` — no suitable DOID
- `ambiguous` — two or more defensible DOIDs

If mapped/keep, fill `human_doid` and `human_relation`.

## Required on every row

```text
reviewer_id
reviewed_at   (YYYY-MM-DD)
human_notes   (one line)
```

Do not reorder columns. Save as UTF-8 CSV. Keep the file names.

## Suggested order

1. `precision_99_B.csv`
2. `blockers_16_B.csv`
3. `cancer_55_B.csv`
4. `mapped_757_sample10_B.csv`
5. `unmapped_208_sample10_B.csv`
6. `tail_919_sample10_B.csv`
7. `auto_839_sample10_B.csv`

## Resources

- DOID: https://www.ebi.ac.uk/ols4/ontologies/doid
- DOID browser: https://disease-ontology.org/
- MeSH: https://meshb.nlm.nih.gov/
- PubMed: https://pubmed.ncbi.nlm.nih.gov/

Search exact names and synonyms first. Use the hierarchy only to choose broader
versus narrower. Do not force a mapping from a weak fuzzy match.

## When finished

Return the seven files, keeping their names, plus this README unchanged. The
coordinator will validate with:

```bash
.venv/bin/python scripts/check_second_reviewer.py
```

Then reviewer A and B will be compared, disagreements adjudicated, and Cohen’s
kappa computed.
