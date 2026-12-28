# Negative-pair and canary policy — confirmation (2026-11-08)

**Decision confirmed: D018.** The canary uses **global ranking over eligible
candidates**, not unmatched or sampled test negatives. Pairs that are absent
from every included positive source are **unlabeled**, not verified negatives,
and must not be scored as AUROC/AUPR negatives.

This memo confirms the policy already recorded in
[`negative_sampling_policy.md`](negative_sampling_policy.md) and D018 in
[`decision_log.md`](decision_log.md). It does not change the protocol.

## Terms

| Term | Definition |
|---|---|
| Known positive | The ncRNA–disease pair is present in at least one included positive source. |
| Unlabeled pair | The pair is absent from all included positive sources. It is **not** a verified negative. |
| Eligible candidate | An ncRNA in the analysis universe that is not a known positive for the test disease. |

## Training

- Unlabeled pairs may be sampled for **training only**.
- Default training ratio: 1:5 unlabeled-to-positive; 1:1 is a sensitivity analysis.
- Sample unlabeled ncRNAs from the same training-degree neighbourhood as the
  positive, with a nearest-degree fallback.
- Exclude the union of all known-positive sources for the disease.
- Sample only inside the training partition. No validation/test unlabeled pair
  is generated as a training negative.

## Evaluation

- Primary canary: **global ranking over eligible candidates** for each test
  disease.
- Report **Hits@k** and **MRR**; report mean rank and percentile rank as
  diagnostics.
- Test unlabeled pairs are **not** scored as AUROC/AUPR negatives.
- AUROC/AUPR are allowed only when an explicitly justified negative set is
  defined; otherwise report them as **not applicable**.
- A 1:99 sampled ranking may be reported only as a clearly labelled secondary
  sensitivity analysis. It is not the primary canary.
- The earlier 1:5 degree-matched sampled **test-negative** run is a historical
  diagnostic only and is **superseded**.

## Canary experiments

1. **Popularity baseline**: score = training disease degree + training ncRNA
   degree; global ranking over eligible candidates; Hits@k and MRR.
2. **Label permutation**: permute positive labels among eligible candidates
   within each test disease; recompute Hits@k/MRR; the empirical null should be
   near the chance level for the candidate universe.
3. **Audit negative control**: a deliberately leaky split must fail the hard
   audit criteria.

Run the canary under:

- warm start,
- size-matched warm,
- size- and class-matched warm,
- disease-cold.

The same candidate universe, tie rule, and metric implementation must be used
across all four controls.

## What must be frozen before the canary result is reportable

- Candidate-universe definition (ncRNA types, evidence filter, minimum degree).
- Union-of-positives hash for every test disease.
- Training sampler seed and degree definition.
- Global-ranking implementation and tie rule.
- Whether any AUROC/AUPR table has a justified negative set (expected: none).
- The exact split manifest hash.

## Consequence for split v1

Split v1 must record the candidate-universe definition and the union-of-positives
hash in its manifest. A canary result that cannot name those two values is not
eligible for the manuscript.
