# How to resolve the 17 v1 blockers

There are **17 decisions** across **16 unique strings**:
- 15 mapping decisions;
- 2 cancer-label decisions;
- `Urologic Neoplasms` appears in both, so it is one row with two decisions.

The working sheet is:

```text
data/curation/v1_blockers_decision_sheet.csv
```

## 1. Open the sheet

Open it in Excel, Numbers, or a CSV editor. Do **not** edit:

- `review_965_consolidated.csv`
- `review_965_ambiguous.csv`
- `cancer_label_adjudication_reviewed.csv`
- `disease_mapping_v0.2.csv`

Edit only the six decision columns in the sheet:

```text
final_decision
final_doid
relation
final_cancer_label
reviewer_id
reviewed_at
notes
```

## 2. Understand the columns

| Column | Allowed values |
|---|---|
| `final_decision` | `mapped`, `unmapped`, `ambiguous`, `keep_mapping` |
| `final_doid` | Required only for `mapped` / `keep_mapping` |
| `relation` | `exact`, `broader`, `narrower` for mapped rows |
| `final_cancer_label` | `DOID_cancer`, `not_cancer`, `ambiguous`, `not_applicable` |
| `reviewer_id` | Your ID or initials |
| `reviewed_at` | `YYYY-MM-DD` |
| `notes` | Short rationale |

Rules:

- `mapped` requires a DOID and a relation.
- `unmapped` and `ambiguous` must leave `final_doid` blank.
- `keep_mapping` is only for `Lymphomatoid Granulomatosis`; it keeps `DOID:0081307`.
- If `Urologic Neoplasms` is `unmapped`, set its cancer label to `not_applicable`.
- Do not use `not_cancer` for a broad neoplasm that includes both benign and malignant disease.

## 3. Recommended conservative defaults

These are suggestions, not automatic decisions. Accept or change them.

| Blocker | Recommended mapping | DOID | Relation | Cancer label | Why |
|---|---|---|---|---|---|
| Laryngeal Neoplasms | unmapped | — | — | — | DOID has only larynx cancer and laryngeal benign neoplasm |
| Insulin Resistance | unmapped | — | — | — | DOID uses it as a T2D synonym; concepts differ |
| Skin Neoplasms | unmapped | — | — | — | Benign and malignant siblings, no generic node |
| Testicular Germ Cell Tumor | unmapped | — | — | — | Pure/mixed/malignant nodes; broad tumor includes non-malignant |
| Neoplasms | mapped | DOID:14566 | broader | — | Neoplasm node, not cancer |
| Hypertension, Pregnancy-Induced | unmapped | — | — | — | Only pre-eclampsia exists |
| Zika Virus Infection | mapped | DOID:0060478 | narrower | — | Zika fever is the general infectious disease node |
| Ependymoma | unmapped | — | — | — | No generic ependymoma node |
| Astrocytoma | unmapped | — | — | — | No generic astrocytoma node |
| Cushing Syndrome | unmapped | — | — | — | No generic node; DOID:446 has a wrong synonym |
| Urologic Neoplasms | unmapped | — | — | not_applicable | No generic node; keep MeSH and exclude from DOID cancer |
| Neurosyphilis | unmapped | — | — | — | No generic neurosyphilis node |
| Heart Failure, Acute | unmapped | — | — | — | No acute generic node |
| Osteochondromatosis | unmapped | — | — | — | DOID synonym spans Ollier disease and HME |
| Uterine Cervical Dysplasia | unmapped | — | — | — | DOID has carcinoma in situ, not dysplasia/CIN |
| Lymphomatoid Granulomatosis | keep_mapping | DOID:0081307 | — | not_cancer | DOID does not classify it as cancer; note grade-3 caveat |

For Urologic Neoplasms, you may alternatively map to `DOID:3996` (urinary system cancer) with relation `narrower` and cancer label `DOID_cancer`, but that collapses a broad neoplasm to cancer. The conservative default is `unmapped` + `not_applicable`.

## 4. How to look up a DOID

Open:

- https://www.ebi.ac.uk/ols4/ontologies/doid
- https://disease-ontology.org/

Search the exact disease name. Check:

1. Is the DOID primary name or an exact synonym equivalent?
2. Is it broader or narrower than the source string?
3. Does it mix benign and malignant disease?
4. If two candidates are siblings, do not choose one.

## 5. Fill the sheet

For each row:

1. Copy the recommended values into the `final_*` columns if you accept them.
2. Or enter your own decision.
3. Add `reviewer_id` and `reviewed_at`.
4. Add a one-line note explaining the decision.

Example for Neoplasms:

```csv
final_decision=mapped,final_doid=DOID:14566,relation=broader,final_cancer_label=,reviewer_id=AB,reviewed_at=2026-11-09,notes=Neoplasm node; not cancer.
```

## 6. Validate

Run:

```bash
.venv/bin/python scripts/validate_blocker_decisions.py
```

The validator will list every missing or inconsistent field. It writes:

```text
data/curation/v1_blockers_decisions.json
```

when all 17 decisions are complete.

Do not proceed if it says `INCOMPLETE`.

## 7. Send it back

When the validator says `complete`, tell me. I will:

1. Apply the 17 decisions to the v0.2 mapping and cancer table.
2. Rebuild associations and entities.
3. Regenerate tiers and 10-repeat splits.
4. Rerun audits and negative control.
5. Hash everything and write `splits/v1.0/MANIFEST.json` and `SPLIT_INDEX_v1.csv`.
6. Archive to `exports/coldstart_splits_v1.tar.gz`.

## 8. What not to do

- Do not guess a DOID to unblock the freeze.
- Do not put a DOID on an `ambiguous` row.
- Do not treat a broad neoplasm as cancer.
- Do not edit the reviewed source files.
- Do not call the result v1 until the validator is complete and the freeze step has run.
