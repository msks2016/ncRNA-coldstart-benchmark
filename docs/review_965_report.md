# 965-case evidence review — consolidated report (2026-11-08)

**Status:** review returned; split v1 **not** frozen. Current v0.1 exploratory
artifacts are untouched.

## 1. Scope

The review pool is the union of:

- `data/curation/review_priority_95.csv` — 940 strings covering 95% of records;
- `data/curation/cancer_label_adjudication.csv` — 55 cancer/neoplasm rows.

The two sets overlap by 30 strings, so the union is **965 unique disease
strings** and **65,937 records**. The consolidated file has one row per string.

**Merge note.** For the 30 overlapping strings, the consolidated file carries the
mapping decision and `cancer_label_adjudication_reviewed.csv` carries the label
decision. Apply the mapping corrections first, then recompute the cancer label.
Three overlaps need coordinated handling: `Urologic Neoplasms` is ambiguous in
both files; `Uterine Cervical Dysplasia` and `Osteochondromatosis` have ambiguous
mappings but a clear `not_cancer` label. `Mesothelioma` is corrected to malignant
mesothelioma (DOID:1790) in the mapping review and `remap_malignant` in the
cancer table; it must be updated before the cancer label is recomputed.

## 2. Method

Evidence hierarchy, applied in this order:

1. exact DOID primary-name or synonym match (DOID release 2026-10-29);
2. unique DOID MeSH xref for the row's MeSH ID;
3. ancestor/descendant tie-break (broad source → broader node; specific source
   → more specific node), with exact primary name winning before the hierarchy
   rule;
4. conservative adjudication: no mapping is forced from a weak fuzzy match.
   Fuzzy candidates were used only to find candidates, never to auto-accept.

The review is **AI-assisted evidence review**, not human double curation.
`reviewer_id` is `dsh-ai-review-v1`. The 15 unresolved rows and a random subset
still need human sign-off before the paper claim.

## 3. Coverage

| Decision | Strings | % strings | Records | % records |
|---|---:|---:|---:|---:|
| mapped | 757 | 78.4% | 60,103 | 91.1% |
| ambiguous | 15 | 1.6% | 367 | 0.6% |
| unmapped | 193 | 20.0% | 5,467 | 8.3% |
| **total** | **965** | **100%** | **65,937** | **100%** |

Mapped relations: `exact` 683, `narrower` 22, `broader` 52.

The 940-string priority-95 subset alone is 734 mapped (78.1%),
60,057 / 65,889 records (91.1%); 13 ambiguous; 193 unmapped. The 25 cancer-only
additions contribute 23 mapped and 2 ambiguous rows.

The unmapped tail is real, not a search failure. Common examples with no DOID
concept: Sepsis (only bacterial sepsis exists), Inflammation, Spinal Cord
Injuries, Acute Lung Injury, Myocardial Reperfusion Injury, Cardiomegaly,
Fibrosis, Neuralgia, Reperfusion Injury, Wounds and Injuries, Keloid, Hypoxia,
Cognition Disorders, Sarcopenia, Precancerous Conditions. The MeSH tier retains
these; the DOID sensitivity loses them. Report the DOID coverage gap, do not
silently drop the rows.

## 4. Concordance with v0

| v0 state | n | Review outcome |
|---|---:|---|
| v0 mapped | 674 | 658 unchanged (97.6% of rows); 6 corrected DOID; 5 → ambiguous; 5 → unmapped |
| v0 unmapped | 291 | 93 newly mapped; 10 newly ambiguous; 188 still unmapped |

Record-weighted v0 concordance among v0-mapped rows is 57,832 / 58,079 =
**99.6%**, but this is a **review-pool concordance**, not a population precision
estimate: the pool is enriched for high-frequency and non-exact strings.

## 5. Changes recommended for merge

`data/curation/review_965_changes.csv` lists all 131 changes:
93 newly mapped, 12 substantive relation changes, 10 newly ambiguous,
6 corrected DOID, 5 mapped → unmapped, 5 mapped → ambiguous.

### 5.1 Six DOID corrections

| String | v0 DOID | Corrected DOID | Reason |
|---|---|---|---|
| Mesothelioma | DOID:2645 benign mesothelioma | DOID:1790 malignant mesothelioma | v0 chose the benign sibling; clinical use is malignant |
| Muscular Diseases | DOID:423 myopathy | DOID:0080000 muscular disease | target was too narrow |
| Spinal Cord Ischemia | DOID:178 vascular disease | DOID:326 ischemia | vascular disease is not an ischemia concept |
| Sexual Dysfunctions, Psychological | DOID:13868 hypoactive sexual desire disorder | DOID:1876 sexual dysfunction | target was one subtype |
| Metabolic Syndrome | DOID:14221 abdominal obesity-metabolic syndrome 1 | DOID:0060611 abdominal obesity-metabolic syndrome | target was a numbered subtype |
| Polycystic Kidney Diseases | DOID:898 ADPKD | DOID:0080322 polycystic kidney disease | target was the dominant subtype only |

### 5.2 Five v0 mappings that should not be used

| String | v0 DOID | Why rejected |
|---|---|---|
| Neurotoxicity Syndromes | DOID:3602 toxic encephalopathy | a narrow manifestation, not the syndrome |
| Pregnancy Complications | DOID:780 placenta disease | not equivalent |
| Seizures | DOID:11832 visual epilepsy | visual epilepsy is a narrow epilepsy subtype |
| Shock, Septic | DOID:14115 toxic shock syndrome | toxic shock is not septic shock |
| Teratozoospermia | DOID:0070167 spermatogenic failure 6 | a specific genetic subtype, not the generic defect |

### 5.3 Five v0 mappings moved to ambiguous

`Insulin Resistance` (DOID:9352 type 2 diabetes carries an “insulin resistance”
synonym), `Cushing Syndrome` (DOID:446 primary hyperaldosteronism carries a
wrong Cushing synonym), `Urologic Neoplasms`, `Osteochondromatosis`,
`Uterine Cervical Dysplasia` (v0 used carcinoma in situ, not dysplasia).

### 5.4 Relation changes

Twelve existing DOID targets change relation; examples:

- `broader`: Carcinoma, Endometrioid; Myocardial Ischemia; Adenomyosis;
  Ichthyosis, Lamellar; Silicotuberculosis; Primary Myelofibrosis;
  Fibrous Dysplasia, Polyostotic.
- `narrower`: Parathyroid Neoplasms; Proliferative vitreoretinopathy;
  Hypersensitivity; Adenoma, Islet Cell; Neurofibromatosis 2.

For standard MeSH “Neoplasms” descriptors that DOID represents only as the
malignant node (Breast Neoplasms → breast cancer, Lung Neoplasms → lung cancer,
etc.), the existing **exact** crosswalk is retained and the asymmetry is recorded
in `review_notes`. Reclassifying all of them as `narrower` would remove the
highest-frequency cancers from the strict DOID sensitivity; that is a policy
choice for the project lead, not a silent review change.

## 6. Rows that still need a human decision

`data/curation/review_965_ambiguous.csv` lists the 15 strings and candidate
DOIDs. They are blockers for v1 because an ambiguous mapping must not enter a
frozen split.

| String | Why ambiguous |
|---|---|
| Laryngeal Neoplasms | DOID has larynx cancer and laryngeal benign neoplasm |
| Skin Neoplasms | DOID has skin benign neoplasm and skin cancer |
| Urologic Neoplasms | DOID has urinary system benign neoplasm and urinary system cancer |
| Neoplasms | DOID aliases include disease of cellular proliferation and cancer |
| Cushing Syndrome | DOID has pituitary and ectopic Cushing, no generic node; DOID:446 synonym is wrong |
| Insulin Resistance | DOID uses the term as a T2D synonym; concepts differ |
| Osteochondromatosis | DOID synonym used for Ollier disease and hereditary multiple exostoses |
| Uterine Cervical Dysplasia | DOID has carcinoma in situ, no generic dysplasia/CIN I–II |
| Testicular Germ Cell Tumor | pure vs mixed germ-cell tumour |
| Ependymoma | benign/myxopapillary/papillary subtypes, no generic node |
| Astrocytoma | malignant/anaplastic/pilocytic subtypes, no generic node |
| Neurosyphilis | asymptomatic/late congenital/tertiary subtypes, no generic node |
| Zika Virus Infection | Zika fever vs congenital Zika syndrome |
| Hypertension, Pregnancy-Induced | pre-eclampsia only; gestational hypertension is distinct |
| Heart Failure, Acute | congestive/systolic/diastolic nodes, no acute generic node |

## 7. Cancer/neoplasm adjudication

`data/curation/cancer_label_adjudication_reviewed.csv` contains all 55 rows.

| Chosen cancer label | Rows |
|---|---:|
| DOID_cancer | 5 |
| not_cancer | 48 |
| ambiguous | 2 |

The 5 DOID cancers are Primary Myelofibrosis, Myelodysplastic Syndromes,
Myeloproliferative Disorders, Essential Thrombocythemia, and Mesothelioma
(remapped to malignant mesothelioma). The 48 not-cancer rows break down as
26 benign neoplasms, 10 hereditary syndromes, 7 not-neoplasms, 4
precancerous/in-situ lesions, and 1 indolent cutaneous mastocytosis.

Decision vocabulary: `confirm_doid_cancer` (DOID cancer positive),
`confirm_benign_neoplasm` (benign tumour, not cancer), `confirm_precancerous`
(in-situ/precursor, not invasive cancer), `confirm_syndrome` (hereditary
predisposition, not cancer), `confirm_not_neoplasm` (not a neoplasm),
`confirm_not_cancer` (indolent mastocytosis), `remap_malignant` (mapping
corrected to a malignant DOID), and `ambiguous` (unresolved).

The 2 unresolved cancer rows are **Urologic Neoplasms** (benign vs malignant
DOID siblings) and **Lymphomatoid Granulomatosis** (grade 3 behaves as lymphoma;
DOID does not classify it as cancer).

Sensitivity definition: 46 rows are in MeSH C04, 9 are not. C04 is **not** a
cancer label:

- 4 DOID cancers (the myeloproliferative neoplasms) are **outside** C04;
- 45 C04 rows are not cancer positives: 43 not-cancer, plus the 2 ambiguous rows;
- C04 includes benign neoplasms, in-situ/precancerous lesions, and syndromes,
  and has clear false positives in this set (Myasthenia Gravis, Polycystic Ovary
  Syndrome, Lambert-Eaton syndrome).

Keep C04 as a clearly labelled sensitivity analysis only. The main cancer label
is DOID cancer.

## 8. Precision audit (200-string sample)

`data/curation/review_sample_200_reviewed.csv` labels the 200-string sample;
`data/curation/mapping_precision_reviewed.json` records the result.

Default stratum: auto-accepted exact matches outside the top 100 (99 rows).

| Metric | Value |
|---|---:|
| Reviewed | 99 |
| Correct (same DOID) | 97 |
| Errors | 2 |
| Precision | 98.0% |
| Wilson 95% CI | 92.9%–99.4% |
| Record-weighted error | 5.9% (59 / 993 records) |

The two errors are `Osteochondromatosis` (1 record, ambiguous between Ollier
disease and hereditary multiple exostoses) and `Insulin Resistance` (58 records,
DOID uses it as a type 2 diabetes synonym). The earlier “99 reviewed, zero
errors, ~3.0% upper bound” assumption is therefore **not** supported; the
record-weighted error is driven by one high-frequency synonym.

This estimate applies to the auto-exact stratum, not to all 2,723 strings. The
965 review is a priority/coverage pool, not a random sample, so its 97.6%
concordance must not be presented as population precision.

## 9. Negative policy and canary

Confirmed: **global ranking over eligible candidates**, not unmatched or
sampled test negatives. Unlabeled pairs are training-only and are not AUROC/AUPR
negatives. Hits@k and MRR are the primary canary metrics; AUROC/AUPR are “not
applicable” unless a justified negative set is defined. The earlier 1:5
sampled-test-negative run is historical and superseded.

See [`negative_policy_confirmation.md`](negative_policy_confirmation.md) for the
full confirmation, including what must be frozen before a canary result is
reportable.

## 10. Split v1 status

`splits/v1.0/` and `exports/coldstart_splits_v1.tar.gz` do **not** exist. No v1
hash was produced. v0.1 exploratory artifacts were left untouched.

v1 is blocked on:

1. the 15 ambiguous mapping rows in §6;
2. the 2 ambiguous cancer rows in §7;
3. the project lead’s merge of the approved corrections (§5).

Recommended freeze order after those are resolved:

1. merge `review_965_consolidated.csv`, applying the corrections and leaving
   ambiguous rows out;
2. merge `cancer_label_adjudication_reviewed.csv`; freeze DOID cancer as the main
   label and C04 as sensitivity;
3. rebuild the harmonized association tables and entities;
4. regenerate the three tiers and the split families with the 10-repeat freeze;
5. rerun the leakage audits (A2/A15/A6b and the negative control);
6. compute content hashes for every split file, the mapping table, the cancer
   table, and the union-of-positives per test disease;
7. write `splits/v1.0/MANIFEST.json` and `SPLIT_INDEX_v1.csv`, then archive.

Do not call the result v1 until the two ambiguous cancer rows and the 15
ambiguous mappings are adjudicated. A v1 that silently drops or guesses them
would not be reproducible.

## 11. Delivered files

| File | Contents |
|---|---|
| `data/curation/review_965_consolidated.csv` | 965 rows in the requested six-column shape |
| `data/curation/cancer_label_adjudication_reviewed.csv` | 55 cancer/neoplasm rows with decisions |
| `data/curation/review_965_changes.csv` | 131 changes vs v0, with change type |
| `data/curation/review_965_ambiguous.csv` | 15 unresolved rows with candidate DOIDs |
| `data/curation/review_sample_200_reviewed.csv` | 200-string precision audit |
| `data/curation/mapping_precision_reviewed.json` | Precision estimate and error list |
| `data/curation/review_965_manifest.json` | SHA-256 provenance for the review inputs and outputs (not split v1) |
| `docs/negative_policy_confirmation.md` | D018 confirmation and canary rules |

The SHA-256 values in `review_965_manifest.json` cover the review inputs and
outputs only. They are **not** split v1 hashes and must not be cited as such.

## 12. Limitations

- Single AI-assisted reviewer; no human double curation or Cohen’s kappa.
- The 965 pool is not random, so it cannot replace the 200-string precision
  sample and cannot support a population precision claim.
- The DOID release is 2026-10-29; later releases may add concepts and change
  synonyms.
- The mapping review does not resolve ncRNA entity aliases, evidence filters, or
  temporal cutoffs; those remain separate protocol items.
- The cancer adjudication is a label QC, not a clinical validation of the raw
  associations.
