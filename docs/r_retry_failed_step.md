# Retry the failed step in R

**Failed step:** the GraphSAGE/MLP iteration did not reproduce or beat
type-matched popularity.  
**R role:** verify the baseline, tie rule, random MRR, and matrix-completion
numbers; R is not used to train GraphSAGE.

## Run

```bash
Rscript scripts/retry_failed_step.R
```

Output:

```text
data/processed/v1.1/r_failed_step_check.csv
```

## What the R check reproduces

| Split | Task | Macro MRR | Random MRR |
|---|---|---:|---:|
| random | popularity | 0.10927 | 0.00573 |
| disease_heldout | popularity | 0.18044 | 0.00513 |
| random | matrix rank 1 | 0.10226 | — |
| random | matrix rank 32 | 0.06293 | — |
| disease_heldout | matrix rank 1 | unsupported | — |

These match the Python values within rounding. Therefore the failure is **not**
a tie-rule or baseline-script bug; the graph model is the failing component.

## R code structure

- `average_rank(target, base)` implements the average-rank tie rule.
- `harmonic_mrr(n)` implements the random-ranking MRR.
- `evaluate_scores()` builds same-type candidate sets, filters known positives,
  and computes macro MRR.
- `run_matrix()` fits rank-1/rank-32 SVD matrix completion on training edges only.

## If you want to retry the model in R

R is suitable for:

- popularity and matrix-completion baselines;
- logistic/GLM content baselines;
- diagnostic tables and plots.

R is **not** suitable for a faithful GraphSAGE implementation without a
specialized graph package. Use Python/PyTorch for the GraphSAGE retry, with the
same gate:

1. hash the gate before running;
2. use disease-heldout validation for early stopping;
3. one architecture, fixed tuning budget;
4. reproduce popularity first, then beat it;
5. leak test: no test edges in the graph.

## Interpretation

The R check says the evaluation is correct. The graph result is a model result,
not a metric artifact. A retry must change the model, not the baseline.
