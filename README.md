# Cold-start generalization in ncRNA–disease association prediction

**COLD-AUDIT** — a coverage-aware, ontology-tiered, leakage-free evaluation protocol for disease-cold ncRNA–disease prediction.

This repository is the public release accompanying the BioSystems (Elsevier) manuscript:

> Cold-start generalization in ncRNA–disease association prediction: a leakage-free evaluation protocol, a popularity baseline and a fixed-budget graph stress test

## What this repository contains

- 11 audited split families built from HMDD v4.0, LncRNADisease v3.0, CircR2Disease v2.0, MeSH and DOID.
- 44,273 unique ncRNA–disease pairs and 2,723 manually reviewed disease strings.
- Popularity, label-propagation, per-type network consistency projection (NCP), GCN, GraphSAGE/MLP, content and matrix-completion baselines.
- A full evaluation grid: GCN three seeds everywhere; GraphSAGE 5 folds × 3 seeds for disease_heldout and family_miRNA; type-specific content across repeats and folds.
- COLD-AUDIT protocol and leakage taxonomy, split audits, human-review records and reproducibility scripts.

## Headline result

Cold-start **direction**, not model class, decides the baseline:

- GraphSAGE and type-specific content exceed popularity in temporal cold; family and degree splits are below analytic chance.
- GraphSAGE is significantly below popularity under disease-cold evaluation (fold/seed difference −0.0087, 95% CI −0.0142 to −0.0036); content is at parity on disease-cold.
- Label propagation and NCP exceed popularity only when the disease is cold.
- GCN never exceeds popularity; warm-start matrix completion has no cold-disease path.

## Key files

- `submission_biosystems/` — final BioSystems submission package, manuscript, title page, cover letter, figures, tables and supplementary material.
- `docs/COLD_AUDIT_protocol.md` — protocol and six-axis leakage taxonomy.
- `scripts/` — ingestion, mapping, split, audit, baseline and figure scripts.
- `splits/` — audited split families.
- `data/processed/` — derived benchmark tables and full-grid results.
- `data/curation/` — human-review records.
- `deployment/` — Zenodo release metadata and upload instructions.
- `CITATION.cff` — citation metadata.

## Reproducibility

```bash
make test
make smoke
```

Python 3.9; pandas, NumPy, SciPy, scikit-learn, PyTorch, matplotlib and python-docx. R 4.6.1 for the hand-written GraphSAGE/MLP.

## Data and code availability

Benchmark archive: Zenodo concept DOI **10.5281/zenodo.24195104**. The full-grid v1.2 archive is the release to upload under the same concept DOI. Raw HMDD, LncRNADisease, CircR2Disease, miRBase and GENCODE data are not redistributed; identifiers, derived tables, splits, audits and hashes are released where licences permit.

## License

CC-BY-4.0 for the released derived data and documentation; see individual source licences for upstream data.
