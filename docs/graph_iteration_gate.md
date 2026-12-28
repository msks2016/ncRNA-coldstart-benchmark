# Graph iteration gate — one GraphSAGE/MLP run

**Date:** 2026-11-12  
**Status:** fixed before the run.  
**Scope:** one GraphSAGE/mean-aggregator/MLP iteration on v1.1-provisional MeSH primary. No content-feature work. No test tuning.

## Data and validation

- Warm split: `splits/v1.1/random/assignments.csv`, repeat 0/fold 0.
- Cold split: `splits/v1.1/disease_heldout/assignments.csv`, repeat 0/fold 0.
- Validation: use the **disease-held-out validation partition** for early stopping on the cold split. Do not use a warm validation set to tune cold performance.
- Test: never used for early stopping or hyperparameter selection.

## Candidate sets and tie rule

- Same ncRNA type only.
- Remove training positives and other known positives of the test disease.
- Ties use **average rank**: `greater + (equal + 1)/2`.
- Report random-ranking MRR as `mean(H_n/n)` over the same candidate sets.

## Baselines

- Type-matched popularity on the **same test pairs and candidate sets**: ncRNA training degree, same tie rule.
- No pooled popularity comparison.
- Paired bootstrap over diseases, 1,000 resamples, fixed seed.

## Fixed budget

- One architecture: GraphSAGE-style mean aggregator with self features + MLP decoder.
- At most 3 hyperparameter configurations, all selected on disease-held-out validation.
- Fixed maximum epochs; early stopping on validation MRR.
- No test-set selection, no per-disease tuning.

## Hard leak test

Before scoring, shuffle or remove the test edges and confirm test scores are bit-identical. If scores change, the graph leaked test edges and the run fails.

## Decision gates

1. **Leak gate:** test-edge shuffle has no effect on scores.
2. **Reproduce popularity:** graph macro MRR ≥ type-matched popularity − 0.005 on the same test pairs.
3. **Beat popularity:** graph macro MRR − popularity ≥ 0.010 and paired 95% CI excludes 0.
4. **Cold sanity:** graph cold MRR ≥ random-ranking MRR and is not lower than warm by more than 0.02 without a documented reason.

## Automatic freeze decision

- If gates 1–4 pass: freeze the model result as v1.1-provisional.
- If gate 1 fails: discard the run; report a bug, not a result.
- If gates 2–4 fail: freeze the **benchmark/negative result**; do not claim graph advantage.
- In all cases, no v1.1-frozen archive at 64.5% DOID; data/splits can be frozen separately.

## Deviation log

This is a single iteration. If it fails, do not run a second architecture without a new gate. Record the configuration, seed, validation curve, and failure mode.
