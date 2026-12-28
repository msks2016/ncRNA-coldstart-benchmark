# Canary results — v1.0-provisional

**Run:** 2026-11-09  
**Split:** v1.0-provisional common test, 4,188 pairs, 620 diseases  
**Candidate sets:** same ncRNA type; training positives removed; other known positives removed for filtered ranking  
**Score:** training ncRNA degree only. **No disease-degree feature.**  
**Ties:** average rank.  
**Permutations:** 200.

## Results

| Control | MRR | Hits@10 | Hits@50 | Percentile | Candidate size |
|---|---:|---:|---:|---:|---:|
| warm full | 0.1474 | 0.1832 | 0.4794 | 0.8690 | 1,460.7 |
| warm size-matched | 0.0865 | 0.1561 | 0.4206 | 0.8401 | 1,460.7 |
| warm size+class-matched | 0.1253 | 0.1755 | 0.4030 | 0.8490 | 1,460.7 |
| disease-cold | 0.1382 | 0.1697 | 0.4432 | 0.8431 | 1,460.7 |

Permutation null:

| Control | MRR mean (95%) | Hits@10 mean | Percentile |
|---|---:|---:|---:|
| warm full | 0.00545 (0.00407–0.00778) | 0.00672 | 0.4999 |
| warm size-matched | 0.00504 (0.00374–0.00722) | 0.00612 | 0.4998 |
| warm size+class-matched | 0.00521 (0.00377–0.00727) | 0.00639 | 0.4996 |
| disease-cold | 0.00507 (0.00375–0.00764) | 0.00669 | 0.5003 |

Analytic chance MRR: **0.00558**.

## Interpretation

- The canary is **not** at chance: ncRNA degree is a strong legitimate signal. This is expected and allowed.
- Label permutation is at chance, so no mechanical leakage or evaluation bug is visible.
- Disease-cold retains most of the popularity signal because ncRNA degree is a property of the ncRNA, not the held-out disease. No disease-degree feature was used.
- The warm/cold popularity gap is small and non-monotonic across controls; it does **not** explain a graph-model cold-start drop. Graph models must be compared against this degree prior.
- This is a machinery check, not a scientific claim. No human precision claim is made.

## Files

- `data/processed/v1.0/canary/global_ranking_popularity.json`
- `data/processed/v1.0/canary/summary.json`
- `scripts/canary_global_ranking_v1.py`
- `scripts/build_v1_canary_controls.py`
