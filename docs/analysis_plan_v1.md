# Analysis plan v1.0-provisional (pre-model)

**Status:** pre-specified before any model or canary run.  
**Release label:** **v1.0-provisional (AI-assisted)**.  
**Hash:** recorded in `docs/analysis_plan_v1.sha256`.

## 0. Provisional status and deviations

v1.0 is a **hash-pinned provisional freeze**, not a validated benchmark.

Pre-specified deviations from the original gates:

1. **DOID distinct-string coverage is 58.7%**, below the original 85% gate. The three-tier design replaced the single coverage gate; this is recorded before models, not after seeing results.
2. **Human double-curation is 0% at freeze.** The 965-case review and the 17 blocker decisions are AI-assisted. A 200-string tail sample is drawn for blind human review.
3. **Release label.** Results from v1.0 are reported as “v1.0-provisional (AI-assisted)” until human sign-off.

If human review changes any mapping, issue **v1.1** and state that the changes were **not result-driven**.

## 1. Hypotheses

- **H1 (cold-start collapse).** Under disease-cold evaluation, the graph-model advantage over a tuned content baseline shrinks toward zero.
- **H2 (content recovery).** A tuned content model recovers most of the warm-start performance under cold-start controls.
- **H3 (matrix completion).** Warm-start matrix completion does not transfer to disease-cold splits.
- **H4 (popularity confound).** A degree-only popularity baseline explains part of the apparent warm-start graph advantage, but not the cold-start result.
- **H5 (family).** The miRNA family-heldout result is weaker than the random-split result; no family claim is made for lncRNA/circRNA.
- **H6 (temporal).** Temporal splits degrade more than random splits, with the 2020/2021 cutoffs showing the largest shift.

## 2. Primary metrics and decision rules

### Ranking

- Per-disease **AUROC** and **AUPR** are primary when a justified negative set exists.
- **Hits@k**, **MRR**, and **percentile rank** are primary when the evaluation uses global ranking without sampled test negatives.
- Macro-average over diseases; report micro/record-weighted as secondary.
- Bootstrap 95% CI over diseases (1,000 resamples, seed fixed).

### Decision rules

- **Graph advantage** = graph model − content baseline on identical test pairs.
- Claim an advantage only if the paired bootstrap 95% CI excludes 0.
- If the CI includes 0, report “no detectable advantage,” not “equivalent.”
- **Content recovery** = (content_cold − popularity_cold) / (graph_warm − popularity_warm); report the ratio with CI, and do not interpret it if the denominator CI includes 0.
- Any failed hard audit stops the run; no model result is reportable.

## 3. Split ladder and gap decomposition

Use the **same test pairs** where possible:

1. warm full training;
2. size-matched warm;
3. size- and class-matched warm;
4. disease-cold.

The sequence isolates:

- **data volume:** warm → size-matched;
- **class shift:** size-matched → class-matched;
- **pure coldness:** class-matched → disease-cold.

The last step is the cold-start effect. Report it as a figure and table.

## 4. Canary design

The canary tests the evaluation machinery; it is not a scientific claim.

### Global ranking

- For each test disease, rank all eligible ncRNAs of the **same type**.
- Remove **training positives** for that disease from the candidate list.
- Keep the held-out test positives as the items to rank.
- Remove other known positives of the disease from the candidate list **for filtered ranking**; report both filtered and unfiltered as sensitivity.
- Ties: use **average rank** (or expected rank under random tie-breaking). Never use arbitrary row order.

### Metrics

- Hits@k, MRR, percentile rank.
- Because candidate-set size differs by ncRNA type, do **not** compare raw MRR across miRNA/lncRNA/circRNA. Report percentile rank and Hits@k scaled to candidate-set size.
- Analytic chance:
  - per-positive MRR under uniform random ranking with n candidates = **H_n / n**;
  - Hits@k chance for one positive = **k / n**.
- Report empirical label-permutation null (at least 200 permutations, same candidate sets) and the analytic chance level.

### Popularity features

- ncRNA training degree is allowed; it is a legitimate signal.
- Do **not** construct a disease-degree feature for held-out diseases.
- If a disease-degree feature is used in warm controls, set it to the training-only value and never leak test-disease degree.

### Label permutation

Permute positive labels within each test disease’s candidate set. Expect chance-level results in every split. Any above-chance result is leakage or an evaluation bug.

## 5. Training negatives

Test evaluation uses no sampled negatives. If a model requires training negatives:

- draw only from entities visible in the training partition;
- treat every pair that is not a training positive as **unlabeled**;
- exclude test entities entirely;
- keep the default degree-matched variant as a sensitivity analysis;
- record the sampler seed and degree definition.

## 6. Closure and tier checks

v1.0 check result:

- every MeSH split contains **MESH-only** disease IDs;
- every DOID split contains **DOID-only** disease IDs;
- no LOCAL or DOID-only pair enters a MeSH training set;
- cold-split validation/test group overlap is **0**.

Files: `splits/v1.0/TIER_BYPASS_CHECK.json` and `scripts/check_tier_bypass.py`.

If a model uses the hybrid graph, it must either exclude non-MeSH training pairs or anchor them to the nearest MeSH ancestor; the default MeSH experiment does neither.

## 7. Validation discipline

- Cold splits: validation diseases/families are disjoint from test and train. Confirmed: overlap 0.
- Degree/family splits: validation entities/families disjoint from test. Confirmed.
- Random/temporal splits: validation is not entity-disjoint by design; tune only on validation, never test.
- Hyperparameters are selected on validation only.

## 8. Human review and versioning

- 965-case review: AI-assisted; 17 blockers resolved.
- 919 unreviewed strings: 200-string stratified tail sample for blind human double curation.
- Expert flag: `Lymphomatoid Granulomatosis` is provisionally `not_cancer` under DOID; grade 3 behaves as lymphoma. A hematopathology/oncology expert must confirm; if changed, v1.1.
- **Cutoff:** if the 757 mapped strings are not double-curated by **2026-11-23 00:00 Asia/Shanghai**, proceed with v1.0-provisional and state the limitation. Do not call the 98.0% estimate human precision before that review.
- Report precision separately:
  - 965 auto-exact stratum: 98.0% (95% CI 92.9–99.4%);
  - tail concept-level acceptance: to be computed.
- If mappings change: v1.1, with a change log and a statement that changes were not result-driven.
- Hold the Zenodo DOI until human sign-off.

## 9. AI assistance

Methods must state that the 965-case mapping review and blocker adjudication were **AI-assisted**, name the model/version (DeepSeek Harness agent), and describe the human sign-off and tail review. Do not describe the review as human double curation.

## 10. Run order

1. Canary on v1.0-provisional.
2. Human tail double-curation.
3. Fix any closure bypass; issue v1.1 if mappings change.
4. Content baselines.
5. Graph models.
6. Final 10-repeat freeze and Zenodo release after human sign-off.
