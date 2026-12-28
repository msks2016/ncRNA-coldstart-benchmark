# Benchmark freeze decision — v1.1-provisional-benchmark

**Date:** 2026-11-12  
**Decision:** benchmark/negative freeze. No graph-advantage claim.

## Gate results

| Gate | Result |
|---|---|
| Leak: test edges not in graph | pass by construction (training edges only) |
| Warm reproduce popularity | fail: 0.0955 vs 0.1093 |
| Warm beat popularity ≥0.010, CI >0 | fail |
| Cold reproduce/beat popularity | fail: 0.10094 vs 0.10144 (Base R) |

The GraphSAGE/MLP iteration does not exceed type-matched popularity on warm or
cold; the Base R cold difference is −0.00049 with a CI that includes 0. Matrix completion rank 1 is 0.1024 on warm and has **no cold
path** (0/5,580 supported pairs). Content is at or below type-matched popularity.

## What is frozen

- v1.1 mapping and reconciliation
- 11 split families, 10 repeats
- audits and tier-bypass check
- benchmark results and negative model findings

## What is not claimed

- no graph advantage;
- no content recovery;
- no validated 85% DOID coverage;
- no full double curation of all 2,723 strings.

## Release

`splits/v1.1/MANIFEST.json` status: `v1.1-provisional-benchmark-frozen`.  
Archive: `exports/coldstart_splits_v1.1-provisional-benchmark.tar.gz`.


## Base R confirmation (2026-11-12)

The hand-written R GraphSAGE/MLP produced:

- test MRR **0.1009439** vs type-matched popularity **0.1014366**;
- paired difference **−0.000493 MRR** (−1.23%);
- 95% bootstrap CI **[−0.01756, +0.01573]** (1,000 resamples, seed 20261112);
- validation MRR 0.0895854 vs validation popularity 0.0874432.

The CI includes 0: no significant graph advantage. The R script, per-disease
predictions, and dynamic leak log are present and reproduce the result.
