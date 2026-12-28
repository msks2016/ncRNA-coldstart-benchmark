# User guide v2 — three-tier design and what to do next

This supersedes `docs/user_guide.md`. It reflects the decision to keep the hybrid data layer but **not** use it as one ontology hierarchy.

> **v1.0-provisional (AI-assisted) is hash-pinned, not validated.** Final mapping, tier counts, split counts, and hashes are in `docs/v1_freeze_report.md`, `splits/v1.0/MANIFEST.json`, and `data/processed/RELEASE_v1.json`. The counts below are the earlier v0.1 exploratory snapshot.

---

## 1. What is already done

I downloaded and processed:

- HMDD v4 — 53,375 human miRNA records.
- LncRNADisease v3 — 12,133 human lncRNA records.
- CircR2Disease v2 — 3,854 human circRNA records.
- DOID — release `2026-10-29`.
- MeSH — 2026 descriptor tree numbers via the NLM API.
- PubMed — publication years for temporal splits.

Canonical result:

| Measure | Value |
|---|---:|
| Records | 69,362 |
| Unique pairs | 44,534 |
| Unique ncRNAs after case canonicalization | 9,908 |
| Distinct disease strings | 2,723 |
| Disease IDs | 2,485 |

ncRNA case canonicalization merged 49 apparent duplicates (9,957 → 9,908). Disease-concept unification reduced 44,818 raw-name pairs to 44,534 concept pairs (284 collapsed).

---

## 2. The three tiers

### Tier A — Main analysis: MeSH tree

- Disease ID: `MESH:<descriptor>`.
- Hierarchy: MeSH tree numbers (dotted prefixes).
- Pairs: 40,267 (90.4% of hybrid pairs); records: 64,389 (92.8%).
- Evidence-filtered main subset: 27,842 pairs.
- Cancer share: 55.5% of pairs; 178 cancer diseases. Neoplasm share: 57.5%.
- Per-type coverage: circRNA 2,887/3,514 (82.2%); lncRNA 9,412/9,887 (95.2%); miRNA 27,968/31,133 (89.8%).
- Disease concepts are unified before splitting: `Gastric cancer` and `Stomach Neoplasms` both become `MESH:D013274`.

### Tier B — Sensitivity: DOID-only

- Disease ID: `DOID:<id>`.
- Hierarchy: DOID ancestors.
- Pairs: 36,911 (82.9%); records: 59,788 (86.2%).
- Evidence-filtered main subset: 25,675 pairs.
- Strict DOID tier (no broader/narrower mappings): 35,635 pairs; evidence-filtered 24,560.
- Cancer share: 63.0% of pairs; 221 cancer diseases. Neoplasm share: 63.8%. More cancer-skewed than MeSH.

### Tier C — LOCAL: training only

- Disease ID: `LOCAL:<normalized name>`.
- Pairs: 1,905.
- No external hierarchy. Never used as a held-out test disease.

The data layer remains hybrid. The **analysis** is tiered.

One cancer definition is frozen: **DOID cancer** for the cancer split; **MeSH C04 neoplasm** is a sensitivity analysis, not a cancer label. The 55 unique disagreement rows are in `data/curation/cancer_label_adjudication.csv` and must be adjudicated before split v1.

Tier A excludes 4,267 pairs (9.6%): circRNA 627 (17.8%), lncRNA 475 (4.8%), miRNA 3,165 (10.2%). Excluded diseases are mostly rare/recent (median degree 1–2). This can flatter Tier A on novel diseases; report it explicitly.

---

## 3. What passes and what does not

| Split | Test pairs | Train pairs | Audit |
|---|---:|---:|---|
| Main MeSH disease-heldout | 27,842 | 83,526 | pass |
| Main MeSH leaf + ontology closure | 14,890 | 62,503 | pass |
| Main MeSH temporal 2020 (gap 1) | 10,511 | 9,876 | pass |
| Main MeSH degree-matched | 27,842 | 83,526 | pass |
| Main MeSH random | 4,176 | 19,490 | pass |
| Main MeSH miRNA family-heldout | 20,123 | 60,369 | pass |
| Sensitivity DOID leaf + closure | 8,697 | 56,457 | pass |
| Sensitivity strict DOID closure | 8,697 | 53,151 | pass |
| Sensitivity DOID cancer-heldout | 16,185 | 45,488 | pass |

### Why “leaf + closure”

A naive closure that tests broad ancestors and descendants removed almost all training data; one DOID fold had empty training. The closure split now tests only **leaf diseases** (no descendants in the data) and excludes their ancestors/descendants from training. Broad ancestors are training-only. This is stricter than a plain disease-heldout and keeps training usable.

### Not built yet

- lncRNA family-heldout: needs GENCODE/Ensembl sequence clusters.
- circRNA family-heldout: needs host-gene/coordinate clusters.
- **The family claim is miRNA-only in v1.** Do not generalize it across ncRNA types.
- Negative pairs.
- Models.

The miRNA family split uses a name-based family proxy (`mir-<number>`, `let-7<a-z>`). It is a real family split for miRNA, but not a sequence-cluster split. Report it as such.

---

## 4. ncRNA identity

Current canonical rules:

| Type | Rule | Remaining issue |
|---|---|---|
| miRNA | lower-case `hsa-...` | precursor/mature aliases not resolved against miRBase |
| lncRNA | upper-case symbol | HGNC/Ensembl aliases not resolved |
| circRNA | upper-case name | coordinate/host-gene aliases not resolved |

We found 4 lncRNA case collisions and 45 circRNA case collisions. Those are merged. This is a minimum fix, not complete entity resolution.

Degree singletons:

- lncRNA: 4,503 / 5,338 (84.4%) have one association.
- circRNA: 2,420 / 2,821 (85.8%).
- miRNA: 582 / 1,816 (32.0%).

Per-ncRNA metrics are undefined for singletons. Use per-disease macro metrics and report singleton counts in cold-start test sets.

---

## 5. What you need to do

### Task A — Review the mapping

The approved **965-case evidence review** has returned and is merged into `data/interim/disease_mapping_v0.2.csv`. 17 blockers remain: 15 ambiguous mappings and 2 ambiguous cancer labels.

Use:

- `data/curation/review_plan.csv` — top 100 + all 1,452 non-exact matches + random 200.
- `data/curation/review_priority_95.csv` — 940 strings covering 95% of records.
- `data/curation/review_sample_200.csv` — the 200-string stratified sample.
- `data/curation/review_queue.csv` — top 150 by record count.
- `data/curation/manual_overrides.csv` — accepted corrections.

At minimum, review:

1. The top 100 by record count.
2. Every non-exact match in `review_plan.csv`.
3. The 20 ambiguous rows using `data/curation/ambiguous_tiebreak.csv` and the written rule in `docs/ambiguous_tiebreak.md`.
4. The 200-string sample, so you can estimate mapping precision, not just coverage.
5. `data/curation/specificity_review.csv` — exact synonym-level matches whose specificity needs a human decision (e.g., Carcinoma, Endometrioid; Adenomyosis; Parathyroid Neoplasms).

Mapping relations are `exact`, `broader`, or `narrower`. The strict DOID sensitivity excludes broader/narrower rows; the full DOID sensitivity includes them.

### Task B — Second curator for the subset

Ask a second person to review the top 100 + the 200 sample independently. Blank sheets are provided:

- `data/curation/curator1_review.csv`
- `data/curation/curator2_review.csv`

Each has columns `review_decision`, `review_doid`, and `review_notes`. Fill them independently, then run:

```bash
PYTHONPATH=src .venv/bin/python scripts/compute_mapping_kappa.py \
  --curator1 data/curation/curator1_review.csv \
  --curator2 data/curation/curator2_review.csv \
  --out data/curation/mapping_kappa.json
```

Report Cohen's kappa for mapped/ambiguous/unmapped, exact DOID agreement among both-mapped strings, and an adjudication log for disagreements.

After adjudication, compute precision with a Wilson 95% CI:

```bash
PYTHONPATH=src .venv/bin/python scripts/mapping_precision.py \
  --reviewed data/curation/review_plan.csv \
  --out data/curation/mapping_precision.json
```

Of the 200 sampled strings, **99 are auto-accepted exact matches outside the top 100** (5 overlap the top 100; 58 identical-name, 43 synonym). AI-assisted review result: 97 correct, 2 ambiguous; **AI-assisted review precision 98.0%** (Wilson 95% CI 92.9–99.4%); record-weighted error **5.9%** (59/993), driven by `Insulin Resistance` (58 records). This is **not human precision** until the 99-row human sheet is completed.

Run the automated MeSH/DOID cancer QC:

```bash
PYTHONPATH=src .venv/bin/python scripts/check_mesh_doid_cancer.py
```

Current independent-subset result: 97.4% row concordance, 98.7% pair-weighted, 99.0% record-weighted; 28 discordant rows, 5 of them DOID benign neoplasms. C04 is neoplasm, not cancer.

This is enough for a defensible “subset double-curated” claim. Do not describe the full 2,723-string mapping as double-curated.

### Task B2 — Adjudicate the cancer/neoplasm disagreements

The 55 rows are reviewed in `data/curation/cancer_label_adjudication_reviewed.csv`: 5 DOID cancers, 48 not-cancer, 2 ambiguous (Urologic Neoplasms, Lymphomatoid Granulomatosis). The main label is **DOID cancer**; **MeSH C04 neoplasm** is the sensitivity definition. Resolve the 2 ambiguous rows before split v1.

### Task C — Add accepted corrections

Add rows to `data/curation/manual_overrides.csv`:

```csv
raw_disease_name,final_doid,mapping_relation,reason
"Some disease",DOID:XXXXXXX,exact,"manually reviewed; exact concept"
```

Then regenerate:

```bash
PYTHONPATH=src .venv/bin/python scripts/build_disease_mapping.py
PYTHONPATH=src .venv/bin/python scripts/build_dataset.py
PYTHONPATH=src .venv/bin/python scripts/build_entities.py --associations data/processed/associations_mesh_main_v1.csv --out data/processed/entities_mesh_main_v1.csv
bash scripts/run_main_mesh_splits.sh
```

### Task D — Confirm the analysis policy

Default:

- Main: MeSH tier.
- Sensitivity: DOID tier.
- LOCAL: training only.

If you want a different policy, say so before models are trained.

### Task E — Licensing

Do not redistribute raw HMDD, LncRNADisease, or CircR2Disease data. CircR2Disease is explicitly copyrighted by Shaanxi Normal University. Share IDs, splits, code, and derived tables only where terms permit.

### Task F — Compute

A graph of ~10k nodes and ~45k edges is small. **CPU is enough for GNNs.** A GPU is optional, not required. The current machine can run the content baselines and small GNNs.

---

## 6. Audit acceptance

Hard criteria and the negative control are in `docs/audit_acceptance.md`.

Run:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_negative_control.py
```

Observed negative-control failures: A2 (entity overlap) and A15 (test node in training graph). The audit detects the deliberate leak.

---

## 7. Evidence filter

Main analysis:

- HMDD: exclude `other` (17,441 records).
- LncRNADisease: keep `Causality == Yes` (6,598 records).
- CircR2Disease: all.

Sensitivity: full evidence set.

This gives 30,721 main pairs in the hybrid layer, 27,842 in MeSH, 25,675 in DOID, and 24,560 in strict DOID.

---

## 8. Temporal composition

- Main MeSH usable years: 27,834 / 27,842; 8 missing.
- Cutoff 2020, gap 1; test 10,511 pairs; train 9,876.
- 20.3% of test pairs contain at least one genuinely new node.
- 79.7% are new pairs of known nodes.
- Rolling cutoffs: 2019 is 2,255 train / 17,958 test; 2021 is 17,323 train / 4,699 test. Size and time are strongly confounded at the extremes.

### Controls

- `splits/controls/temporal_size_matched_random` uses the same 9,876 / 7,447 / 10,511 sizes with random pairs. It controls for training size.
- `splits/controls/common_test_warm` and `common_test_disease_cold` use the same 4,176 test pairs. Warm train = 20,116; cold train = 1,485.
- To remove the size confound, `common_test_warm_size_matched` uses 1,485 warm training pairs; `common_test_warm_size_class_matched` matches both size and the cold cancer fraction (11.9%); `common_test_warm_size_matched_noncancer` matches size with 0% cancer. All use the same 4,176 test pairs.
- Cold training has 595 diseases; top 5 diseases account for 6.1% of pairs. This is the clean same-test comparison.
- The random split is drawn from the same 27,842-pair MeSH pool, but its test set is not the same as the disease-heldout test set.

Report the new-node and known-node regimes separately.

---

## 9. Provenance

See:

- `data/raw/MANIFEST.json`
- `data/processed/MANIFEST_v0.json`

Release metadata:

- HMDD v4.0
- LncRNADisease v3.0
- CircR2Disease v2.0
- DOID `releases/2026-10-29`
- NLM MeSH 2026 descriptors, accessed 2026-11-07
- Python 3.9.6, pandas 2.1.4

---

## 10. Suggested order from here

1. **Start human review now**, beginning with the 940 strings in `review_priority_95.csv`. It is the long pole and does not depend on code.
2. **Adjudicate the 55 cancer/neoplasm disagreements** in `cancer_label_adjudication.csv`.
3. **Freeze split v1 with hashes** after that adjudication.
4. **Run canaries**:
   - popularity baseline under random vs disease-cold;
   - label permutation, expected AUROC ≈ 0.5;
   - negative-control audit.
5. **Confirm the negative-sampling policy** in `docs/negative_sampling_policy.md`.
6. Then run content baselines and the first cold-start comparison.

The earlier canary used sampled 1:5 degree-matched test negatives; it is **superseded**. The current protocol is global ranking over eligible candidates, with unlabeled pairs training-only and no test-negative AUROC. Hits@k/MRR are primary. The global-ranking canary is pending the evidence review and split v1 freeze.

After your review decisions:

1. Resolve miRNA precursor/mature IDs against miRBase.
2. Resolve lncRNA symbols against HGNC/Ensembl and build sequence clusters.
3. Resolve circRNA host-gene/coordinate aliases.
4. Generate negative pairs.
5. Build leakage-free sequence/ontology features.
6. Run content baselines and the first cold-start comparison.
