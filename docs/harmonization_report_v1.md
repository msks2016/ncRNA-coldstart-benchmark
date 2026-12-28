# Harmonization report v1 — three-tier disease ontology design

**Date:** 2026-11-07  
**Status:** exploratory freeze, hybrid data layer, three analysis tiers.  
**Manifest:** `data/processed/MANIFEST_v0.json`  
**Supersedes:** `docs/harmonization_report_v0.md`

> **v1.0-provisional update:** the hash-pinned split bundle and final mapping/cancer numbers are in `docs/v1_freeze_report.md`, `splits/v1.0/MANIFEST.json`, and `data/processed/RELEASE_v1.json`. The exploratory numbers below are retained for provenance.

---

## 1. Data actually ingested

| Source | Version | Records used | Unique ncRNAs | Unique disease strings | Unique pairs |
|---|---|---:|---:|---:|---:|
| HMDD | v4.0 | 53,375 | 1,816 | 2,360 | 31,133 |
| LncRNADisease | v3.0 | 12,133 | 5,334 | 436 | 9,887 |
| CircR2Disease | v2.0 | 3,854 | 2,776 | 275 | 3,514 |
| **Total** | — | **69,362** | **9,908** | **2,723** | **44,534** |

ncRNA identity normalisation reduced 9,957 apparent ncRNAs to 9,908 canonical entities (49 case-variant duplicates merged). Disease-concept unification reduced 44,818 raw disease-name pairs to **44,534 concept pairs** (284 collapsed); 260 ncRNA–concept groups had multiple raw disease names. miRNA IDs are lower-case `hsa-...`; lncRNA and circRNA IDs are upper-case. LncRNA HGNC/Ensembl and circRNA coordinate-level resolution still need external annotation.

Filters:

- HMDD: human `hsa-` miRNAs only; viral miRNAs and cluster labels removed.
- LncRNADisease: `Homo sapiens`, `ncRNA Category == LncRNA`.
- CircR2Disease: human/human-like species.
- Unique pairs collapse on `(ncrna_type, ncrna_id, disease_id)`.

---

## 2. Three-tier disease design

The hybrid data layer is retained, but it is **not** used as a single hierarchy.

### Tier A — Main analysis: MeSH tree backbone

- Disease ID: `MESH:<descriptor>`.
- Hierarchy: MeSH tree numbers (dotted prefixes).
- Used for disease-heldout, leaf-disease closure, temporal, degree-matched, random, and miRNA family splits.
- DOID is carried alongside for cancer labelling and comparability.
- Pairs: **40,267** (90.4% of hybrid pairs); records: 64,389 (92.8%).
- Evidence-filtered main subset: **27,842** pairs.
- Per-type coverage: circRNA 2,887/3,514 (82.2%); lncRNA 9,412/9,887 (95.2%); miRNA 27,968/31,133 (89.8%).
- Cancer share: 55.5% of pairs; 178 cancer diseases. Neoplasm share: 57.5%.

**Disease concepts are unified before splitting.** A DOID with a MeSH cross-reference inherits one canonical MeSH concept. For example, `Gastric cancer` and `Stomach Neoplasms` both become `MESH:D013274`; `Hepatocellular carcinoma` and `Carcinoma, Hepatocellular` both become `MESH:D006528`. This closes the cross-source duplicate-node leak.

### Tier B — Sensitivity: DOID-only

- Disease ID: `DOID:<id>`.
- Hierarchy: DOID ancestors.
- Used only as a sensitivity analysis.
- Pairs: **36,911** (82.9%); evidence-filtered main subset: **25,675**.
- Strict DOID tier (exclude broader/narrower mappings): **35,635** pairs; evidence-filtered **24,560**.
- Disease-class mix: **63.0% cancer pairs**, 221 cancer diseases; 63.8% neoplasm pairs. The MeSH tier is 55.5% cancer (178 diseases) and 57.5% neoplasm. DOID remains more cancer-skewed and must be reported.

### Tier C — LOCAL: training only

- Disease ID: `LOCAL:<normalized name>`.
- No resolvable external hierarchy.
- Pairs: **1,905**.
- Excluded from ontology-aware test sets. Never used as a held-out disease.

### Overlap

| Tier | Pairs |
|---|---:|
| MeSH | 40,267 |
| DOID | 36,911 |
| DOID strict | 35,635 |
| LOCAL | 1,905 |

Most DOID-mapped diseases also have a MeSH concept; the tier tables are the source of truth. The main MeSH analysis does **not** silently treat a DOID lung-disease node and a MeSH acute-lung-injury node as unrelated; it uses one hierarchy only.

Tier A excludes **4,267 pairs (9.6%)**: circRNA 627 (17.8%), lncRNA 475 (4.8%), miRNA 3,165 (10.2%). Excluded diseases have median degree 1–2 and median year 2019–2021, i.e. the rare/recent tail is disproportionately dropped. This can flatter Tier A on truly novel diseases; report it as a limitation. Details: `data/processed/tier_a_exclusions.csv`.

---

## 3. Mapping review plan

The mapping table has 2,723 distinct strings. 1,271 are “exact” name/synonym matches; the remainder need review. “Exact” does not validate specificity. A short specificity-review list is in `data/curation/specificity_review.csv` (e.g., Carcinoma, Endometrioid; Adenomyosis; Parathyroid Neoplasms).

Review artifacts:

- `data/curation/review_plan.csv` — top 100 by record count + all 1,452 non-exact matches + a random 200-string sample. 1,627 unique strings after overlaps. The top 100 hold 48,300 records (69.6%); 940 strings are needed for 95% record coverage.
- `data/curation/review_sample_200.csv` — 200-string stratified random sample.
- `data/curation/review_priority_95.csv` — 940 strings covering 95% of records.
- `data/curation/review_queue.csv` — top 150 review/unmapped strings by record count.
- `data/curation/ambiguous_tiebreak.csv` — the 20 ambiguous rows with the written rule in `docs/ambiguous_tiebreak.md`.
- `data/curation/manual_overrides.csv` — accepted corrections, with `mapping_relation` (`exact`, `broader`, `narrower`).

The approved **965-case evidence review** has returned and is merged into `data/interim/disease_mapping_v0.2.csv`; 17 blockers remain (15 ambiguous mappings + 2 ambiguous cancer labels).

Precision is now estimated on the 200-string sample. Of the 200, **99 are auto-accepted exact matches outside the top 100** (5 overlap the top 100; 58 identical-name, 43 synonym). Of those 99, 97 are correct and 2 are ambiguous.

- **AI-assisted review precision: 98.0%** (Wilson 95% CI 92.9–99.4%). This is not human precision; human double-curation was 0% at freeze.
- Record-weighted error: **5.9%** (59/993 records), driven by `Insulin Resistance` (58 records).
- The two errors are `Osteochondromatosis` and `Insulin Resistance`.
- The earlier zero-error ~3.0% upper-bound assumption is not supported.

Second curator: blank independent sheets are `data/curation/curator1_review.csv` and `curator2_review.csv`. Run the top 100 + the 200-string sample independently, then compute Cohen's kappa with `scripts/compute_mapping_kappa.py` on the decision category and exact DOID agreement. Do not claim double curation for the full table unless it is actually double-curated.

---

## 4. ncRNA identity resolution

Current state:

| Type | Canonical rule | Duplicates found | Remaining risk |
|---|---|---|---|
| miRNA | lower-case `hsa-...` | 0 case collisions | precursor/mature aliases not resolved against miRBase yet |
| lncRNA | upper-case symbol | 4 case collisions (8 IDs → 4) | HGNC/Ensembl aliases not resolved yet |
| circRNA | upper-case name | 45 case collisions | coordinate/host-gene aliases not resolved yet |

The 45 circRNA collisions are real: `CircFOXM1`/`circFOXM1`, `HSA_CIRC_...`/`hsa_circ_...`, etc. They are merged by case-fold. This is a minimum fix, not a complete entity-resolution system.

Degree singletons:

- lncRNA: 4,503 / 5,338 (84.4%) have one association.
- circRNA: 2,420 / 2,821 (85.8%) have one.
- miRNA: 582 / 1,816 (32.0%) have one.

Per-ncRNA metrics are undefined for singletons; the primary metric remains per-disease macro AUROC. Cold-start ncRNA test sets must report how many singletons they contain.

---

## 5. Evidence filter

Main analysis uses:

- HMDD: exclude code `other` (17,441 records); keep all specific evidence codes.
- LncRNADisease: `Causality == Yes` (6,598 records); non-causal records are sensitivity.
- CircR2Disease: all records (3,854).

This yields 30,721 evidence-filtered main pairs in the hybrid layer, 27,842 in MeSH, 25,675 in DOID, and 24,560 in strict DOID.

Sensitivity runs use the full evidence set. The HMDD code distribution and the filter are recorded in `data/interim/records_long.csv`.

---

## 6. Exploratory splits and audits

All are 1 repeat, K=5, minimum 1 positive per test disease. They are feasibility checks, not the final benchmark.

| Split | Test pairs | Train pairs | Test diseases | Audit |
|---|---:|---:|---:|---|
| Main MeSH disease-heldout | 27,842 | 83,526 | 1,365 | pass |
| Main MeSH leaf + ontology closure | 14,890 | 62,503 | 917 | pass |
| Main MeSH temporal 2020 (gap 1) | 10,511 | 9,876 | 1,010 | pass |
| Main MeSH degree-matched | 27,842 | 83,526 | 1,365 | pass |
| Main MeSH random | 4,176 | 19,490 | — | pass |
| Main MeSH miRNA family-heldout | 20,123 | 60,369 | 1,330 | pass |
| Sensitivity DOID leaf + closure | 8,697 | 56,457 | 779 | pass |
| Sensitivity strict DOID closure | 8,697 | 53,151 | — | pass |
| Sensitivity DOID cancer-heldout | 16,185 | 45,488 | — | pass |

### Why leaf-only closure

A naive closure that tests both broad ancestors and specific descendants removes almost all training data: broad MeSH/DOID ancestors can be related to hundreds of diseases, and one fold had empty training. The leaf-only closure tests only diseases with no descendants in the data, then excludes their ancestors/descendants from training. This keeps training usable and still blocks cross-hierarchy leakage. Broad ancestors remain training-only and are never test diseases in the closure split.

### What is still missing

- lncRNA family-heldout: sequence clusters need GENCODE/Ensembl annotation.
- circRNA family-heldout: host-gene/coordinate clusters need annotation.
- **The family-heldout claim is miRNA-only in v1.** Do not generalize it to lncRNA or circRNA until the corresponding groupings are built.
- Final 10-repeat freeze.
- Negative pairs.
- Models.

---

## 7. Temporal composition

- Usable years: 27,834 / 27,842 main MeSH pairs; 8 missing.
- Cutoff 2020, gap 1: test 10,511 pairs; train 9,876.
- Test pairs with at least one genuinely new node: **2,134 (20.3%)**.
- Test pairs between known nodes: **8,377 (79.7%)**.
- Rolling cutoffs: 2019 gives 2,255 train / 17,958 test; 2021 gives 17,323 train / 4,699 test. Size and time are strongly confounded at the extremes.

The temporal split therefore mixes two regimes. Report them separately.

### Temporal controls

- A **size-matched random control** uses the same train/validation/test sizes as temporal 2020 (9,876 / 7,447 / 10,511) but samples pairs at random. It passes the random audit. Use it to separate a temporal effect from a training-size effect.
- A **common-test control** fixes the 4,176 random-split test pairs and compares:
  - warm: train on all other pairs (20,116 train / 3,550 val);
  - disease-cold: remove every disease in the common test from training (1,485 train / 226 val).
  
  The raw warm/cold comparison is confounded by training size (13.5×) and disease class. I therefore added:
  - **size-matched warm**: 1,485 train / 226 val / 4,176 test;
  - **size- and class-matched warm**: 1,485 / 226 / 4,176, with cancer fraction matched to the cold training set (11.9%);
  - **size-matched non-cancer warm**: 1,485 / 226 / 4,176, cancer fraction 0%.
  
  The cold training set has 595 diseases; its top 5 diseases account for 6.1% of pairs. All controls pass audit. The random split is drawn from the same 27,842-pair MeSH pool, but its test set is not the same as the disease/closure test sets. The common-test controls are the clean same-test comparison.

---

## 8. MeSH/DOID cancer QC

Automated check: `scripts/check_mesh_doid_cancer.py`.

- Independent subset: **1,080 rows** where the raw string has its own MeSH lookup and an independently matched DOID.
- MeSH C04 vs DOID neoplasm concordance: **97.4% of rows**, **98.7% of pairs**, **99.0% of records** (28 discordant rows).
- Of the 28 discordant rows, **5 are DOID benign neoplasms**. That is verified, not assumed; the remaining disagreements include syndromes, hyperplasia, and mapping-specificity issues.
- Cancer-vs-C04 and neoplasm-vs-C04 disagreements overlap: **55 unique rows** (50 cancer-vs-C04, 28 neoplasm-vs-C04, 23 both) are in `data/curation/cancer_label_adjudication.csv`.
- An additional 34 rows have a MeSH ID inherited from the DOID cross-reference; their concordance is 100% by construction and is reported separately as ontology consistency, not mapping accuracy.
- C04 is **neoplasms**, not cancer. `is_cancer` is DOID-first; `is_neoplasm` is separate. Do not call a C04 MeSH term “cancer” unless DOID cancer ancestry or a malignant name supports it.
- One frozen cancer definition: **DOID cancer** (`DOID:162` descendants) for the cancer split; **MeSH C04 neoplasm** is a sensitivity analysis, not a cancer label.
- The 55 unique disagreement rows are adjudicated in `data/curation/cancer_label_adjudication_reviewed.csv`: 5 DOID cancers, 48 not-cancer, 2 ambiguous. The 2 ambiguous rows are Urologic Neoplasms and Lymphomatoid Granulomatosis.
- The 965 review is merged into `data/interim/disease_mapping_v0.2.csv`; 17 blockers remain (15 ambiguous mappings + 2 ambiguous cancer labels). Split v1 is not frozen.
- The DOID cancer-heldout split has 16,185 test pairs and 45,488 training pairs; audit passes.

---

## 9. Canary protocol and historical run

**Current protocol (D018):** global ranking over eligible candidates. Pairs absent from all known-positive sources stay unlabeled; sampled unlabeled pairs are training-only. Test unlabeled pairs are not AUROC negatives. Metrics are Hits@k and MRR; AUROC/AUPR are “not applicable” unless a justified negative set is defined.

A first pass used sampled 1:5 degree-matched **test** negatives. It is retained only as a historical diagnostic:

| Control | Macro AUROC, combined popularity | Disease-only | Permuted |
|---|---:|---:|---:|
| Size/class-matched warm | 0.538 | 0.500 | 0.500 |
| Disease-cold | 0.535 | 0.500 | 0.500 |

That run is **superseded** and must not be used as the canary result for the paper. It showed no mechanical leakage under permutation, but the positive control was weak because per-disease ranking neutralizes disease popularity and degree matching removes most ncRNA popularity.

The global-ranking canary is pending the evidence review and split v1 freeze.

## 10. Audit acceptance and negative control

Hard acceptance criteria are in `docs/audit_acceptance.md`.

The negative control injects a test disease into training. It must fail:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_negative_control.py
```

Observed failures: A2 (entity overlap) and A15 (test node in training graph). This demonstrates that the audit detects the intended leak.

---

## 11. Provenance

See `data/raw/MANIFEST.json` and `data/processed/MANIFEST_v0.json`.

Release metadata:

- HMDD v4.0
- LncRNADisease v3.0
- CircR2Disease v2.0
- DOID `releases/2026-10-29`
- NLM MeSH 2026 descriptor JSON, accessed 2026-11-07
- Python 3.9.6, pandas 2.1.4

Raw data are not redistributed.

---

## 12. Decision

Proceed with the three-tier design:

- MeSH main analysis.
- DOID sensitivity, with explicit cancer skew.
- LOCAL training-only.

Do not report the exploratory splits as final. Do not claim full DOID coverage. Do not claim lncRNA/circRNA family-heldout until the corresponding groupings exist.

Next: resolve the 17 remaining rows, freeze split v1 with hashes, then run the global-ranking canary under warm/size-matched/class-matched/disease-cold controls. Negative-sampling policy: `docs/negative_sampling_policy.md`.
