# User guide v1 (superseded)

> **Superseded by [user_guide_v2.md](user_guide_v2.md).**

This guide is for the project lead. It assumes no command-line expertise beyond copying commands into Terminal.

---

## 1. What I already did

I downloaded and processed the public data:

- HMDD v4: human miRNA–disease records.
- LncRNADisease v3: human lncRNA–disease records.
- CircR2Disease v2: human circRNA–disease records.
- DOID: the disease ontology used for mapping and cancer ancestry.
- PubMed metadata: publication years for temporal splits.

I then built:

- `data/processed/associations_v0.csv` — 44,550 unique ncRNA–disease pairs.
- `data/processed/entities_v0.csv` — ncRNA and disease metadata.
- `data/interim/disease_mapping_v0.csv` — the disease mapping table.
- `data/curation/review_queue.csv` — the top 150 mappings that need review.
- `splits/exploratory/` — five exploratory splits that pass the leakage audit.
- `docs/harmonization_report_v0.md` — the full data report.
- `data/processed/MANIFEST_v0.json` — SHA-256 hashes for the frozen v0 files.

Everything runs in the local `.venv/`. You do not need to install Python packages yourself.

---

## 2. The one big finding you need to understand

DOID mapping is **not complete**, and that is a scientific result, not a bug.

| Measure | Value |
|---|---:|
| Pairs with a DOID | 36,927 / 44,550 |
| Record-weighted DOID coverage | 86.2% |
| Distinct disease-string DOID coverage | 55.6% |

Why the gap?

HMDD uses MeSH disease names. DOID has no entry for many generic concepts, such as “Sepsis”, “Inflammation”, “Fibrosis”, “Acute Lung Injury”, “Reperfusion Injury”, “Cardiomegaly”, or “Keloid”. The high-frequency cancers map well, so most **records** have a DOID, but many **distinct names** do not.

The current solution is a **hybrid ID**:

- `DOID:...` when the mapping is reliable.
- `MESH:...` when an exact MeSH descriptor exists but no reliable DOID does.
- `LOCAL:...` when neither exists.

This lets us keep all 44,550 pairs. DOID-only analyses remain possible by filtering on `disease_id_type == "DOID"`.

**Do not claim 85% distinct-string DOID coverage.** The honest claim is 86.2% record-weighted and 55.6% distinct-string, with MeSH/local fallbacks.

---

## 3. What you need to do now

### Task A — Review the mapping queue

Open:

```text
data/curation/review_queue.csv
```

It is sorted by record count. Start at the top. These are the terms where the automatic mapper was not confident.

For each term you recognize, decide:

- Is the suggested DOID correct? If yes, accept it.
- Is there a better DOID? If yes, look it up at https://www.ebi.ac.uk/ols4/ontologies/doid or https://disease-ontology.org/.
- Is there no DOID equivalent? Leave it as `MESH:...` or `LOCAL:...`.
- Is the term not a disease? Mark it for exclusion.

You do **not** need to review all 2,723 strings. Reviewing the top 50–100 by record count is enough for the first pass.

### Task B — Add accepted corrections

Open:

```text
data/curation/manual_overrides.csv
```

It has three columns:

```csv
raw_disease_name,final_doid,reason
```

Add one row per correction:

```csv
"Some disease",DOID:XXXXXXX,"manually reviewed; exact concept"
```

Do **not** edit the raw files. Do **not** edit `disease_mapping_v0.csv` directly; it is regenerated from the override table.

### Task C — Regenerate the mapping and data

From the project folder:

```bash
PYTHONPATH=src .venv/bin/python scripts/build_disease_mapping.py
PYTHONPATH=src .venv/bin/python scripts/build_dataset.py
PYTHONPATH=src .venv/bin/python scripts/build_entities.py
bash scripts/run_exploratory_splits.sh
PYTHONPATH=src .venv/bin/python scripts/freeze_v0.py
```

This can take a few minutes. The scripts print summaries. If a command fails, copy the last 20 lines of the error to me.

### Task D — Decide the disease-ID policy

Choose one:

1. **Hybrid main analysis** (current default): all 44,550 pairs; DOID-only sensitivity.
2. **DOID-only main analysis:** 36,927 pairs; cleaner ontology, but loses 17% of pairs and many diseases.

I recommend option 1, with the DOID-only subset as a pre-specified sensitivity analysis.

### Task E — Decide whether to invoke Gate 1

Gate 1 is optional. Invoke it only if you need to make a formal stop/go decision about the disease vocabulary.

If invoked, the current evidence is:

- 86.2% record-weighted coverage → passes an 85% record target.
- 55.6% distinct-string coverage → fails an 85% distinct-string target.
- Mapping is single-curated → fails a 100% double-curated target.

That would force a scope decision. If we do not invoke Gate 1, we proceed with the hybrid policy and report the gap.

### Task F — Confirm licensing and authorship

- Do not upload raw HMDD, LncRNADisease, or CircR2Disease files to GitHub or Zenodo.
- Share IDs, splits, code, and derived tables only where the source terms permit.
- CircR2Disease is explicitly copyrighted by Shaanxi Normal University; check before redistributing any raw rows.
- Decide who the human curator will be if we later claim double curation.

---

## 4. What I will do next

Assuming the hybrid policy is accepted:

1. Add miRBase/GENCODE sequence annotation so the **ncRNA-family split** is real, not an entity-heldout proxy.
2. Generate **negative pairs** with degree matching and exact union-of-positives exclusion.
3. Build leakage-free sequence/ontology features.
4. Run content baselines (ridge, gradient boosting, kNN, dual encoder).
5. Run matrix-completion and GNN baselines under the same splits and tuning budget.
6. Produce the first real random-vs-cold-start comparison.

---

## 5. What not to do

- Do not edit files in `data/raw/`.
- Do not edit `data/processed/associations_v0.csv` by hand.
- Do not add rows to `disease_mapping_v0.csv` by hand; use `manual_overrides.csv`.
- Do not treat `MESH:` or `LOCAL:` IDs as DOID in the manuscript.
- Do not report the exploratory splits as the final benchmark; they use 1 repeat and a minimum of 1 positive per disease.
- Do not describe the synthetic demo as a result.

---

## 6. Where to look

| Question | File |
|---|---|
| What data are in the benchmark? | `data/processed/associations_v0.csv` |
| How were diseases mapped? | `data/interim/disease_mapping_v0.csv` |
| What needs review? | `data/curation/review_queue.csv` |
| What are the coverage numbers? | `docs/harmonization_report_v0.md` |
| What splits exist? | `splits/exploratory/*/audit.json` |
| What are the hashes? | `data/processed/MANIFEST_v0.json` |
| What is the overall protocol? | `docs/protocol.md` |
