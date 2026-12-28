# Sequence acquisition plan — 2026-11-12

## Downloaded

| Source | File | Status |
|---|---|---|
| miRBase mature.fa | `data/raw/mirbase/mature.fa` | 8/8 raw hashes OK; 6.1 MB |

miRBase coverage of v1.1 miRNA IDs:

- 1,468 miRNA IDs
- **1,078 (73.4%)** map to mature sequences via precursor name matching
- 390 need ID harmonization (e.g. `hsa-mir-101a`, `hsa-mir-0308`, `hsa-let-7`)

Processed table: `data/interim/mirna_mature_sequences.csv`.

## lncRNA

GENCODE v44 lncRNA transcripts downloaded (`data/raw/gencode/gencode.v44.lncRNA_transcripts.fa.gz`).  
Processed table: `data/interim/lncrna_sequences.csv`.

- 1,635 unique lncRNA IDs
- **853 (52.2%)** map by gene symbol to a GENCODE lncRNA transcript
- 782 need alias/HGNC harmonization or are non-GENCODE names

Plan:

1. Map symbols through Ensembl REST/HGNC.
2. Fetch canonical transcript cDNA for mapped genes.
3. Use GENCODE lncRNA FASTA as a bulk fallback.
4. Store only sequence-derived features, not raw sequences, if licensing requires.

## circRNA

IDs include `hsa_circRNA_*`, coordinates (`CHR...`), and names.

Plan:

1. Map `hsa_circRNA_*` through circBase.
2. Derive coordinate-based sequences from hg19/hg38 with UCSC or Ensembl.
3. Use CircR2Disease gene-symbol fields as fallback features.
4. Respect CircR2Disease copyright; do not redistribute raw sequences.

## circRNA status

circBase FASTA URLs currently return 404. Use CircR2Disease gene-symbol
fields and coordinate-based derivation as fallback; do not invent sequences.

## Feature plan

- miRNA: 2–4-mer counts, seed sequence, family.
- lncRNA: k-mers, length, GC, exon count, gene-level expression proxies if available.
- circRNA: host gene, length, k-mers, exon structure.
- Missing sequence: explicit missingness indicator; do not impute zeros silently.

## Gate

Do not run the final 10-repeat model comparison until sequence coverage is
reported per RNA type. A content model with 73% miRNA and 0% lncRNA/circRNA
sequence coverage is not a strong sequence baseline.
