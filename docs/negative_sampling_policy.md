# Canary and unlabeled-pair policy (v0.2, adopted)

## Core distinction

- **Known positive:** present in at least one included positive source.
- **Unlabeled:** absent from all known-positive sources. This is **not** a verified negative.
- **Eligible candidate:** an ncRNA that is not a known positive for the test disease and is in the analysis universe.

## Training

- Unlabeled pairs may be sampled for **training only**.
- Draw only from entities visible in the training partition; **exclude test entities entirely**.
- Treat any pair that is not a training positive as **unlabeled**.
- Default training ratio: 1:5 unlabeled-to-positive; 1:1 sensitivity.
- Degree matching: sample unlabeled ncRNAs from the same training-degree neighborhood as the positive; nearest-degree fallback. Keep this as the sensitivity variant, not the only sampler.
- Exclude the union of all known-positive sources for the disease.
- Generate training unlabeled pairs inside the training partition only.
- Record the sampler seed, degree definition, and training-visible entity hash.

## Evaluation

- Primary canary: **global ranking over eligible candidates** for each test disease.
- Restrict candidates to the same ncRNA type; remove training positives for the disease.
- Filtered ranking removes the other known positives of the disease; report filtered and unfiltered as sensitivity.
- Ties use **average ranks**, never file order.
- Test unlabeled pairs are **not** treated as negatives. They are not scored as AUROC negatives.
- Report Hits@k, MRR, and percentile rank; raw MRR is not comparable across ncRNA types.
- AUROC/AUPR are allowed only when an explicitly justified negative set is defined; otherwise label them “not applicable.”
- A 1:99 sampled ranking may be reported as a secondary, clearly labeled sensitivity analysis, but it is not the primary canary.

## Canary experiments

1. **Popularity baseline**:
   - score = training disease degree + training ncRNA degree;
   - global ranking over eligible candidates;
   - Hits@k and MRR under random vs disease-cold.
2. **Label permutation**:
   - permute the positive labels among eligible candidates within each test disease;
   - recompute Hits@k/MRR;
   - empirical null should be near the chance level for the candidate universe.
3. **Audit negative control**: a deliberately leaky split must fail A2/A15/A6b.

## What must be frozen

- Candidate-universe definition.
- Union-of-positives hash.
- Training sampler seed and degree definition.
- Global-ranking implementation and tie rule.
- Whether any AUROC/AUPR table has a justified negative set.

## Status

The earlier popularity run used sampled 1:5 degree-matched **test** negatives. It is retained only as a historical diagnostic and is **superseded** by the global-ranking protocol above.
