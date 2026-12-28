# Base R GraphSAGE result — disease-heldout

**Result:** `data/processed/v1.1/r_graphsage_disease_heldout.csv`  
**SHA-256:** `dacf0fe3825390bfc3147211d52df34337c4f31bd03042277cac1abe4e3fde5d`  
**Per-disease:** `data/processed/v1.1/graphsage_per_disease_predictions.csv`  
**SHA-256:** `376ed677e376d6d0f4624cc88da5782eb5e46b3c15e2cf1f45144939c014f4e6`  
**Script:** `scripts/run_graphsage_R.R`  
**SHA-256:** `e05a3d50bdb9f45b0419e9778fe123166debcf8bdd7ee8f94d3f9909c4e7d3f7`  
**Leak log:** `data/processed/v1.1/graphsage_leak_check_log.txt`  
**SHA-256:** `e1fe394a12d349f7bd31c5b9d73b03d62f6ca09c926b91e9e56378a281c369fd`  
**Gate:** `docs/graph_iteration_gate.md`, SHA-256 `c6f40992216ea55806dc034b2f711b7c1db3d703d9679176cd5b58ce984dffeb`

## Result

| Metric | GraphSAGE | Popularity |
|---|---:|---:|
| Test MRR, disease-heldout | **0.1009439** | **0.1014366** |
| Validation MRR | 0.0895854 (epoch 36) | 0.0874432 |

Paired difference: **−0.000493 MRR**  
Relative difference: **−0.49%**  
95% bootstrap CI (1,000 resamples, seed 20261112): **[−0.01756, +0.01573]**

The CI includes 0. This is **no significant advantage**, not a significant loss.

Configuration: hidden 64, dropout 0.3, lr 0.001, weight decay 1e-5,
150 epochs, patience 10, message fraction 0.8, 5 negatives/positive,
batch 2048, eval every 2, validation diseases capped at 400, seed 20261112.

## Reproducibility checks

- `stopifnot` asserts test/validation edges and disease IDs are absent from the
training graph.
- The leak log is generated from those assertions.
- `mrr_for()` and `calc_per_disease_mrr()` use `greater + 1 + equal/2`.
- Bootstrap seed is set immediately before resampling (`BOOT_SEED=20261112`).
- Clean `Rscript scripts/run_graphsage_R.R` regenerates the result, per-disease
table, and leak log.

## What can be claimed

- The hand-written R GraphSAGE is mathematically sound (gradient check
  8.18e-09; scoring trick 1.11e-16).
- It does **not** beat type-matched popularity on disease-cold test.
- The negative result is consistent with the Python GraphSAGE pilot.

## Limitations

- Validation popularity is written to the result CSV (`val_pop=0.0874432`).
- One split, one seed, one fixed architecture; not a universal graph-model claim.
- No per-pair rank file, only per-disease MRR.

## Decision

> Under disease-cold evaluation, the Base R GraphSAGE/MLP does not significantly
> exceed type-matched popularity (ΔMRR −0.0005; 95% CI includes 0). No graph
> advantage is claimed.
