# Data directory

No raw source data are committed to this repository. The database licenses and
terms of use must be checked before any redistribution.

## Layout

```text
data/raw/        untouched downloads, one directory per source/version
data/interim/    parsed tables, entity resolution, DOID candidates
data/processed/  frozen analysis tables (associations, negatives, features)
data/curation/   disease mapping table and curation notes
data/demo/       synthetic smoke-test data (not scientific evidence)
```

## Required raw inputs

| Source | Version | What we need |
|---|---|---|
| HMDD | v4.x | miRNA ID, disease name, PMID, evidence type, species |
| LncRNADisease | v3.x | lncRNA ID, disease name, PMID, evidence type, species |
| circR2Disease | v2.x | circRNA ID, disease name, PMID, evidence type, species |
| MNDR (optional) | v3.x | ncRNA ID, disease name, PMID, evidence type |
| DOID | pinned OBO release | DOID ID, name, synonyms, xrefs, parents |
| miRBase | pinned release | mature miRNA ID, sequence, family/seed |
| GENCODE | pinned release | lncRNA gene/transcript, locus, host gene, biotype |

## Download record

For every file, record:

- source and version;
- URL and access date;
- license/terms;
- file size and SHA-256;
- preprocessing steps;
- known caveats (e.g., disease names in free text, missing PMIDs).

Put this in `data/raw/MANIFEST.json` (not committed if it contains sensitive
paths, but archived with the Zenodo release where permitted).

## Association table (minimum schema)

```csv
ncrna_id,disease_id,label,year,ncrna_type,source,pmid
```

Extra columns are allowed and preserved. One row per unique
`(ncrna_id, disease_id)` after harmonization; provenance is retained separately.

## Entity table (minimum schema)

```csv
entity_type,entity_id,family_id,cluster_id,is_cancer,doid_ancestors,degree
```

`entity_type` is `ncrna` or `disease`. `doid_ancestors` is semicolon-separated.

## DOID mapping table

See `data/curation/disease_mapping_template.csv` and
`data/curation/curation_guidelines.md`.
