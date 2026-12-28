# Pre-model status — v1.0-provisional

**The global-ranking canary has been run on v1.0-provisional. No baseline or graph model has been run.**

## Conditions requested before running

| Condition | Status |
|---|---|
| Release labeled provisional, not validated | **Done** — `v1.0-provisional (AI-assisted)` in manifest and release descriptor |
| Coverage deviation recorded | **Done** — 58.7% DOID distinct-string coverage vs 85% gate |
| Human double-curation gap recorded | **Done** — 0% at freeze |
| Tail review | **Done** — full 919 strings, 162 mapped / 574 unmapped / 183 ambiguous |
| 757 mapped + 208 unmapped/ambiguous | **Done** — reviewer A |
| 99-row human precision | **Done** — 97/99 = 98.0% |
| Closure bypass checked | **Done** — no LOCAL/DOID-only pairs in MeSH splits |
| Validation group disjointness checked | **Done** — cold-split test/val overlap 0 |
| Canary protocol refined | **Done** — `docs/canary_protocol_v1.md` |
| Training-negative rule written | **Done** — `docs/negative_sampling_policy.md` |
| Analysis plan written and hashed | **Done** — `docs/analysis_plan_v1.md`, SHA-256 `efe2dc7a…` |
| Independent hash re-check | **Done** — `data/processed/HASH_VERIFICATION_v1.json`; all 11 splits pass |
| Clean-checkout reproduction | **Limited** — raw data are licensed/not committed; code tests pass, hashes are independently verified |
| Zenodo DOI held | **Yes** — no DOI created |
| Human-curation cutoff | **2026-11-23 00:00 Asia/Shanghai** — proceed with stated limitation if incomplete |
| AI assistance disclosed | **Done** — in analysis plan and reproducibility note |

## Open before a scientific claim

1. Global-ranking canary: **done** — `docs/canary_results_v1.md`.
2. Full auto_839: complete; 807/839 = 96.2% agreement with v1. Fix 5 ambiguous DOIDs and reviewer metadata.
3. Complete reviewer B on a targeted subset.
4. Obtain expert sign-off on `Lymphomatoid Granulomatosis` (provisional `not_cancer`).
5. If mappings change, issue v1.1 and state changes were not result-driven.
6. Then run content baselines and graph models.

## Closure bypass detail

`splits/v1.0/TIER_BYPASS_CHECK.json` shows every MeSH split is MESH-only and every
DOID split is DOID-only. `Pancreatic Carcinoma` (DOID-only, 554 records) is **not**
in the MeSH tier training set. A hybrid graph would bypass closure; the default
MeSH experiment must not use it.

## Canary refinements recorded

Filtered ranking, same-type candidate sets, average tie ranks, percentile rank,
analytic chance MRR `H_n/n`, 200+ label permutations, no test negatives, and
training-only unlabeled pairs.

## Files

- `data/processed/RELEASE_v1.json`
- `splits/v1.0/MANIFEST.json`
- `splits/v1.0/TIER_BYPASS_CHECK.json`
- `data/processed/HASH_VERIFICATION_v1.json`
- `data/curation/tail_sample_200_v1.csv`
- `data/curation/mapped_double_curation_757.csv`
- `docs/analysis_plan_v1.md`
- `docs/canary_protocol_v1.md`
- `docs/tail_curation_plan.md`
- `docs/double_curation_plan.md`
