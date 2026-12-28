# Cold-start ncRNA–disease benchmark — split v1.0

**Archive:** `coldstart_splits_v1.0-provisional-ai-assisted.tar.gz`  
**Also:** `coldstart_splits_v1.tar.gz` (same bytes)  
**Archive SHA-256:** `9c04228802865ed93f8e28483d3f3ca0b89d29842f1c98c18bb6998618bb3873`

## Contents

- `splits/v1.0/MANIFEST.json`
- `splits/v1.0/SPLIT_INDEX_v1.csv`
- `splits/v1.0/UNION_OF_POSITIVES.json`
- 11 split directories, each with `assignments.csv`, `manifest.json`, `audit.json`, and `union_of_positives.json`
- `data/interim/disease_mapping_v1.0.csv`
- `data/curation/cancer_label_v1.0.csv`
- `data/curation/v1_blockers_decisions.json`
- `data/curation/v1_blockers_decision_sheet.csv`
- review and policy reports

## Verify

```bash
shasum -a 256 -c coldstart_splits_v1.tar.gz.sha256
tar -xzf coldstart_splits_v1.tar.gz
```

Check:

```text
splits/v1.0/MANIFEST.json              f91213dd83bdca5cf0a15843b93913ce8ef9f974c58f2aff20dacbeac0099039
data/interim/disease_mapping_v1.0.csv  234f5940049c45a09c7224e8eac8058fa6a63c78c0e76c4c280b460c1dc80fec
data/curation/cancer_label_v1.0.csv    ab3a90c7256132cbb3ab36ccf01f53d80a7edc35fd81a6a24a9917ad0b1afddb
```

## Status

- v1.0 frozen; all 11 split families pass audits.
- 10 repeats for degree, closure, disease-heldout, family, random, DOID closure/strict, and cancer.
- Temporal splits are single-cutoff (2019, 2020, 2021).
- No model or canary result is included.
