# Harmonization report v0.1 (superseded)

> **Superseded by [harmonization_report_v1.md](harmonization_report_v1.md).** This file is retained for the audit trail.

**Date:** 2026-11-07  
**Status:** exploratory freeze; hybrid disease identifiers; DOID-only coverage is conditional.  
**Manifest:** `data/processed/MANIFEST_v0.json`

---

## 1. Inputs actually ingested

| Source | Version | Records used | Unique ncRNAs | Unique disease strings | Unique pairs |
|---|---|---:|---:|---:|---:|
| HMDD | v4.0 | 53,375 | 1,816 | 2,360 | 31,133 |
| LncRNADisease | v3.0 | 12,133 | 5,338 | 436 | 9,888 |
| CircR2Disease | v2.0 | 3,854 | 2,821 | 275 | 3,529 |
| **Total** | — | **69,362** | **9,957** | **2,723** | **44,550** |

Filters applied:

- HMDD: human `hsa-` miRNAs only; viral miRNAs and cluster labels excluded.
- LncRNADisease: `Homo sapiens`, `ncRNA Category == LncRNA` only. Both causal and non-causal records are retained with a `causality` flag.
- CircR2Disease: human/human-like species labels only.
- Duplicate records collapse to unique `(ncrna_type, ncrna_id, disease_id)` pairs; PubMed IDs and source provenance are retained.

The raw data are not redistributed. See `data/raw/MANIFEST.json` for URLs, sizes, and SHA-256 hashes.

---

## 2. Disease mapping

### DOID-only result

| Metric | Value |
|---|---:|
| Distinct disease strings in analysis | 2,723 |
| Auto-accepted DOID strings | 1,513 |
| Distinct-string DOID coverage | **55.6%** |
| Records with a DOID | 59,788 / 69,362 |
| Record-weighted DOID coverage | **86.2%** |
| Manually overridden high-frequency strings | 10 |
| Still in review/unmapped | 1,210 distinct strings |

By source:

| Source | Distinct-string DOID coverage | Record-weighted DOID coverage |
|---|---:|---:|
| CircR2Disease | 67.6% | 91.1% |
| HMDD | 54.9% | 83.5% |
| LncRNADisease | 72.5% | 96.7% |

### Why distinct-string coverage is low

HMDD's disease vocabulary is MeSH, and DOID does not contain generic concepts such as “Sepsis”, “Inflammation”, “Fibrosis”, “Acute Lung Injury”, “Reperfusion Injury”, “Cardiomegaly”, or “Keloid”. Many HMDD rows are concentrated in a small number of well-mapped cancers, so record-weighted coverage is much higher than distinct-string coverage.

This is a real finding, not a parser bug. Do not claim 85% distinct-string DOID coverage.

### Operational decision

Use a **hybrid disease identifier** for the main benchmark:

| ID type | Meaning | Pairs |
|---|---|---:|
| `DOID:*` | auto-accepted or manually overridden DOID | 36,927 |
| `MESH:*` | exact MeSH descriptor, no reliable DOID | 5,718 |
| `LOCAL:*` | normalized source string, no reliable external ID | 1,905 |

Consequences:

- Disease-held-out, degree-matched, temporal, and random splits can use all 44,550 pairs.
- Cancer-held-out and DOID ontology features use the DOID subset and must report the excluded MESH/LOCAL cancers.
- The paper must state that DOID coverage is **86% by records, 55.6% by distinct strings**, and that MeSH/local fallbacks are not DOID.

The top 150 review candidates are in `data/curation/review_queue.csv`. Manual overrides are in `data/curation/manual_overrides.csv`.

---

## 3. Exploratory splits

Version: `v0.1-exploratory` (1 repeat, K=5). These are feasibility checks, not the final 10-repeat benchmark.

| Split | Test pairs | Test diseases | Audit | Notes |
|---|---:|---:|---|---|
| Disease-held-out | 44,550 total; 8,910 per fold | 2,485 | pass | all disease IDs disjoint |
| Cancer-held-out | 21,690 total; 4,338 per fold | 408 | pass | DOID closure checked; MESH/LOCAL cancers have no DOID ancestry |
| Degree-matched ncRNA | 44,550 total; 8,910 per fold | 2,485 | pass | max degree SMD 0.0054 |
| Temporal 2020 (gap 1) | 18,136 | 1,846 | pass | train 14,822; val 11,582 |
| Random | 6,683 | 1,166 | pass | optimistic reference; entity overlap expected |

All audits used a minimum of 1 positive per test disease because the real degree distribution is extremely skewed: the median disease has 3 pairs and 25% have 1. A final minimum-positives threshold must be chosen after a power analysis, not inherited from the synthetic plan.

### What is not ready

- **ncRNA-family-held-out:** not run. miRNA name-based families can be derived, but proper lncRNA sequence clusters need GENCODE/miRBase sequence annotation. Running the current fallback would silently become entity-held-out, which is not the intended split.
- **Final 10 repeats:** not run yet.
- **Negative sampling:** not implemented yet. The current split files contain positives only.
- **Human double curation:** not done. Mapping is single-curated plus automated candidates.

---

## 4. Temporal and degree facts that affect design

- Year range: 2010–2026; 10 pairs have no year.
- 39,190 pairs are from 2018–2022. A cutoff of 2020 gives a usable train/validation/test split; earlier cutoffs would leave too little training data.
- Disease degree is highly skewed: median 3, 75th percentile 8, maximum 1,590.
- ncRNA degree is also skewed: median 1, 75th percentile 1, maximum 509.

These facts mean per-disease macro metrics must be restricted to diseases with enough positives, or reported with hierarchical shrinkage. Otherwise the macro average is dominated by singleton diseases.

---

## 5. Decision for this phase

Proceed with the hybrid-ID benchmark and run the full pipeline. Treat the DOID-only subset as the ontology-aware sensitivity analysis. Do not stop for Gate 1; record the coverage gap as a limitation and a result.

If a collaborator requires strict DOID-only evaluation, the fallback is HMDD-only, but that would still not reach 85% distinct-string coverage unless broad MeSH terms are mapped to DOID parents. That mapping would collapse distinct diseases and must be reported separately.
