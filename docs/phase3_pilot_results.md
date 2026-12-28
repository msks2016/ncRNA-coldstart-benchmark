# Phase 3 pilot results — 2026-11-12

Single-fold pilots on v1.1-provisional. No test negatives. Type-matched
popularity is computed on the same test pairs and candidate sets. Ties use
average rank. Random-ranking MRR is analytic `H_n/n`.

## Matrix completion

| Variant | Split | Supported | Coverage | Macro MRR |
|---|---|---:|---:|---:|
| rank 1 | random warm | 4,106 / 4,185 | 98.1% | **0.1024** |
| rank 1 | disease-cold | 0 / 5,580 | **0%** | not defined |

The rank-1 model is the fairer bias/popularity check; it recovers most of the
popularity signal. Even so, it remains below type-matched popularity (0.1093).
Cold diseases are structurally unsupported.

## GraphSAGE/MLP iteration

One fixed architecture, 30 epochs, disease-heldout validation early stopping,
training edges only, self-loops, sequence/ontology/name/degree features.

| Split | Graph MRR | Type-matched popularity | Difference | Paired 95% CI | Random MRR |
|---|---:|---:|---:|---|---:|
| random warm | 0.0955 | 0.1093 | **−0.0137** | [−0.0218, −0.0062] | 0.0057 |
| disease-cold | 0.1538 | 0.1804 | **−0.0267** | [−0.0404, −0.0143] | 0.0051 |

The graph model does **not reproduce popularity** on either split. It is
significantly worse. The random-ranking MRR is ~0.005, so the result is not a
tie artifact.

## Gate decision

| Gate | Result |
|---|---|
| Leak: test edges not in graph | pass by construction (train edges only) |
| Reproduce popularity | **fail** warm and cold |
| Beat popularity by ≥0.010 with CI >0 | **fail** |
| Cold sanity | graph > random, but below popularity |

**Automatic decision: freeze as a benchmark/negative result; do not claim graph advantage.**

The earlier GCN pilot (MRR 0.028) is discarded as a broken implementation and is
not reported.

## Honest headline

No model beats type-matched popularity on these single-fold pilots. The benchmark
and leakage controls are the contribution; predictive-model claims are not
supported.
