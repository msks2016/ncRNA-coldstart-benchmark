# Canary protocol v1.0-provisional

**Status:** pre-specified; not run.  
**Parent plan:** `docs/analysis_plan_v1.md`.

## 1. Candidate sets

For each test disease:

- restrict to ncRNAs of the **same type** (miRNA / lncRNA / circRNA);
- exclude **training positives** for that disease;
- for the filtered-ranking variant, also exclude the other known positives of that disease;
- include the held-out test positives as items to rank.

MRR is not comparable across ncRNA types because candidate-set size differs. Report:

- percentile rank;
- Hits@k scaled by candidate-set size;
- per-disease AUROC where a justified negative set exists;
- raw MRR only within a fixed candidate-set size.

## 2. Ties

Popularity and degree scores produce many ties. Use **average ranks** (or expected rank under random tie-breaking), not file order. Document the tie rule in the canary manifest.

## 3. Metrics and chance levels

For a candidate set of size n and one positive under uniform random ranking:

- per-positive MRR chance = **H_n / n**;
- Hits@k chance = **k / n**;
- percentile-rank chance = 0.5.

For multiple positives, report per-positive MRR and first-hit MRR separately. Do not mix them.

## 4. Label permutation

- Permute positive labels within each test disease’s candidate set.
- At least 200 permutations; same candidate sets and tie rule.
- Expect chance-level results in every split.
- Any above-chance result is leakage or an evaluation bug.

## 5. Popularity features

- ncRNA training degree is a legitimate signal; it should beat chance in disease-cold.
- No disease-degree feature may be constructed for held-out diseases.
- In warm controls, disease degree must be training-only.

## 6. Gap decomposition

Use identical test pairs across:

1. warm full;
2. size-matched warm;
3. size-and-class-matched warm;
4. disease-cold.

Report the stepwise gap:

- volume: warm → size-matched;
- class shift: size-matched → class-matched;
- pure coldness: class-matched → disease-cold.

## 7. Training negatives (models only)

- Draw only from training-visible entities.
- Treat every non-training-positive pair as **unlabeled**.
- Exclude test entities entirely.
- Keep the default degree-matched variant as a sensitivity analysis.
- Test evaluation uses **no sampled negatives**.

## 8. Run gates

- Canary runs on v1.0-provisional only after this plan’s hash is recorded.
- Any hard audit failure stops the run.
- The canary is a machinery check, not a scientific claim.
