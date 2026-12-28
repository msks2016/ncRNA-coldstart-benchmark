# Workspace audit and next steps — 2026-11-12

## Verdict

The data, mapping, split, and audit machinery is strong. The workspace is **not
yet publication-ready** because the core model comparison has not been run.

Status: **v1.1-provisional**, not a validated freeze.  
Coverage: DOID distinct-string 64.5%; DOID record 89.4%.  
Canary: run.  
Baselines: not implemented or run.

## What is solid

- 69,362 records; 44,273 v1.1 pairs; 2,723 reviewed disease strings.
- 11 v1.1 split families, 10 repeats for partition splits; all audits pass.
- Tier-bypass check passes; no DOID/LOCAL rows in MeSH training.
- Raw-input hashes: 6/6 verified.
- 24/24 unit tests pass.
- Human review complete for the 2,723 strings; targeted 443-row second review.
- Reviewer B attestation present; pre-adjudication exact-DOID agreement 100%
  where both reviewers mapped.
- Canary is at chance under permutation; ncRNA-degree popularity is strong and
  legitimate, including disease-cold.

## What is missing or risky

1. **No baseline models.** The central claim — graph models lose their advantage
   under cold start, content features recover it — is untested. This is the main
   scientific gap.
2. **v1.1 coverage is 64.5% distinct.** The waiver is valid for internal
   provisional work, not for a validated/frozen release.
3. **Cancer endpoint is post hoc.** 238 ancestry-derived cancers + 55-row
   override sheet; MDS/MPN excluded. Strict-DOID sensitivity exists. Report this
   as a post hoc amendment, not as pre-registration.
4. **Release metadata is stale.** README still says v1.0; the v1.1 release
   descriptor still says B attestation is pending; analysis plan still says 0%
   human review. Fix before any external release.
5. **No v1.1 archive.** Do not create a frozen archive at 64.5%.
6. **Repository hygiene.** Many R review scripts, backups, and review folders sit
   at the workspace root. Move them under `review/` or exclude from the release.
7. **No commit/tag.** `git status` is entirely untracked. For reproducibility,
   commit the code and docs and tag the provisional release.

## Recommended procedure

### Phase 0 — cleanup (1–2 days)

1. Update README to v1.1-provisional.
2. Update `splits/v1.1/RELEASE_DESCRIPTOR.md`: B attestation resolved, no archive.
3. Update `docs/analysis_plan_v1.md`: human review complete; B targeted; coverage
   waiver; cancer endpoint post hoc; re-hash the plan.
4. Fix the stale “three reviewer IDs” line in `docs/human_review_qc_round1.md`.
5. Move `review_*.R`, `My findings at review/`, and backups under `review/` or
   `archive/`; add to `.gitignore` if not part of the release.
6. Commit code/docs; tag `v1.1-provisional`.

### Phase 1 — baseline pilot (1 week)

Use **v1.1-provisional MeSH main** as primary; DOID as sensitivity.

- Content baseline: disease ontology/name features + ncRNA type/degree +
  pair-level ontology similarity; logistic regression and a tree model.
- Popularity baseline: already done.
- Matrix completion: warm-start only; test transfer to disease-cold.
- Graph baseline: start with a simple GraphSAGE/GCN on the bipartite graph; no
  test edges; inductive features for cold diseases.
- Train negatives: training-visible entities only; test evaluation by global
  ranking, no sampled test negatives.
- Controls: warm full, size-matched, size+class-matched, disease-cold.
- Metrics: per-disease macro AUROC/AUPR, Hits@k, MRR, percentile rank;
  bootstrap CIs; 10 repeats.

**Go/no-go after pilot:**

- If content baseline beats popularity and graph models show a warm advantage
  that shrinks in cold, proceed to full experiments.
- If graph models do not beat content even warm, the paper becomes a negative
  benchmark paper; still publishable, but rewrite the claim.
- If results are unstable, do not tune on test; revisit features/splits.

### Phase 2 — full experiments (2–3 weeks)

- All three RNA types; miRNA family; temporal cutoffs; cancer split.
- Ablations: ontology, degree, sequence, graph edges, negative sampler.
- Leakage ablations: random vs disease-cold; warm matrix completion; canary.
- Paired bootstrap and effect sizes; multiple-comparison correction.
- Freeze analysis code and seeds before the final 10-repeat run.

### Phase 3 — mapping decision and release (1–2 weeks)

- Decide: (a) primary MeSH tier + DOID sensitivity with 64.5% limitation, or
  (b) pursue 85% via parent-term expansion.
- Do not force 85% with weak mappings. A documented lower gate + power analysis
  is better than fabricated coverage.
- If 85% is reached, rebuild v1.2 and re-audit.
- Create the archive and Zenodo DOI only after the final freeze and human sign-off.

## Publication positioning

- Main analysis: **MeSH tier**, because pair/record coverage is high and the
  ontology is clean.
- DOID: **sensitivity**, explicitly limited to 64.5% distinct-string coverage.
- Report mapping precision (98.0%), targeted second-review exact-DOID agreement
  (100%), coverage, and the post hoc cancer endpoint.
- Do not claim “fully human double-curated” or “85% coverage.”
- A negative or mixed result is publishable if the benchmark and audits are
  transparent.

## Do not do

- Do not freeze v1.1 at 64.5% as validated.
- Do not chase 85% before the baseline pilot.
- Do not tune on test or reuse test pairs across model selection.
- Do not claim human double curation beyond the targeted 443-row B review.
- Do not create a Zenodo DOI before the final human/provenance sign-off.

## DOID 85% feasibility (2026-11-12)

See `docs/doid_85_feasibility.md`. Only 163 of 967 unmapped/ambiguous
strings have any DOID candidate; mapping all gives 70.5%, not 85%. Reaching
85% needs 396 strings with no candidate, many of which are not DOID diseases.
Do not force this.

## Content pilot result (2026-11-12)

A single-fold content-only pilot on `disease_heldout` repeat 0/fold 0
(16,743 train positives; 5,580 test positives; 269 test diseases) was run.

| Model | Macro MRR | Hits@10 | Hits@50 | Percentile |
|---|---:|---:|---:|---:|
| popularity (ncRNA degree) | 0.3072 | 0.2830 | 0.5047 | 0.8812 |
| content, logistic | 0.3138 | 0.2890 | 0.5185 | 0.8829 |
| content, GBDT | 0.2466 | 0.2197 | 0.4523 | 0.8920 |

**Interpretation:** current content features do **not** recover a meaningful
gain over popularity. The logistic model is +0.007 MRR; the GBDT is worse on
top-k. This is a warning for H2, not a final result — one fold, no sequence
features, no family features for lncRNA/circRNA, no hyperparameter tuning.

**Implication:** do not jump to a GNN comparison yet. First improve the content
representation (sequence k-mers, miRNA family, disease semantic similarity,
neighbor-weighted collaborative features), or accept that the paper's content
baseline is weak and frame the result accordingly.

**No test negatives were used.** Ranking is same-type candidate ranking with
other known positives filtered.

### Type-specific content pilots

Single-fold, logistic, no feature selection:

| Type | Content MRR | Popularity MRR |
|---|---:|---:|
| miRNA | 0.1554 | 0.1579 |
| lncRNA | 0.1394 | 0.1354 |
| circRNA | 0.0105 | 0.0485 |

No type shows a meaningful gain. The content claim is not supported by the
current feature set. Improve features/regularization before GNN.

## Phase 3 pilot result (2026-11-12)

- Matrix completion rank 1: warm random MRR 0.1024.
- Matrix completion: cold supported 0/5,580 pairs.
- GraphSAGE/MLP: warm 0.0955 vs type-matched popularity 0.1093
  (difference −0.0137, 95% CI −0.0218 to −0.0062); cold 0.1538 vs 0.1804.
- Automatic gate: freeze as benchmark/negative result; do not claim graph
  advantage. The broken GCN is discarded.
