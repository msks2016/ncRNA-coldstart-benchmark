# Leakage audit specification

The audit is a first-class deliverable. Every frozen split ships with an `audit.json` and a manifest hash. A result from an unaudited split is not reportable.

---

## 1. Hard checks

| ID | Check | Failure means |
|---|---|---|
| A1 | No pair occurs in more than one partition within a repeat/fold | split generator bug |
| A2 | Disease-held-out: no disease ID in train and test/validation | entity leakage |
| A3 | Family-held-out: no family/cluster ID in train and test | family leakage |
| A4 | Degree-matched: no held-out entity ID in train | entity leakage |
| A5 | Cancer-held-out: no test cancer in train | target leakage |
| A6 | Cancer-held-out: no DOID ancestor/descendant of a test cancer in train | ontology leakage |
| A7 | Temporal: max train year ≤ cutoff − gap | future leakage |
| A8 | Temporal: min test year > cutoff | future leakage |
| A9 | No duplicate rows per repeat/fold/pair | join bug |
| A10 | No empty or single-class partitions | degenerate split |
| A11 | Test positives per disease ≥ pre-registered minimum | unstable estimate |
| A12 | Degree SMD < 0.10 for degree-matched splits | degree confounding |
| A13 | Manifest hash matches assignments | artifact tampering |
| A14 | Negative pairs are absent from the union of positive sources | false-negative leakage |
| A15 | Test nodes are isolated in the training graph | graph leakage |

---

## 2. Soft diagnostics

- Label prevalence by partition.
- Entity-degree distribution by partition.
- Number of test diseases with <10 positives.
- Number of singleton families.
- Missing-year rate.
- Overlap between train and test disease names after normalization (should be zero for cold-start).
- Similarity of feature distributions (SMD for top features).

Soft diagnostics do not automatically fail a split, but must be reported and investigated if extreme.

---

## 3. Negative-control permutations

Run these on the pilot models, not every configuration:

1. **Label permutation within training:** shuffle training labels, keep graph structure and features fixed. Test performance should be at chance. A above-chance result indicates pipeline leakage.
2. **Entity-ID permutation for cold-start keys:** randomly reassign family/cluster labels, then rerun the audit. The audit must still catch the intended overlaps; if it does not, the audit is incomplete.
3. **Random-feature model:** replace content features with Gaussian noise. Establish the chance floor for the metric and candidate universe.
4. **Negative-only holdout:** evaluate a model trained on a graph with test edges removed but test nodes present as isolated nodes. Compare with the proper cold-start split; a large gap indicates graph leakage.

---

## 4. Embedding ablation

Three feature sets, same splits and tuning budget:

- **M0:** leakage-free main features (sequence, family/cluster, DOID ontology).
- **M1:** M0 + static disease-definition embeddings.
- **M2:** M0 + abstract embeddings.

M2 is **literature-aware**, not leakage-free. For temporal splits, M2 must use abstracts published before the cutoff. Even then, a language model pretrained on the full PubMed corpus has seen future text; report this limitation explicitly.

---

## 5. Audit output schema

```json
{
  "split_id": "disease_heldout",
  "version": "v1.0",
  "manifest_hash": "sha256:...",
  "generated_at": "2026-11-07T...",
  "checks": [
    {"id": "A1", "status": "pass", "details": "..."},
    {"id": "A6", "status": "fail", "details": "DOID:1612 found in train for test DOID:3908"}
  ],
  "soft_diagnostics": {...},
  "passed": false
}
```

A split is frozen only when `passed = true` for all hard checks.

---

## 6. What the audit does not prove

- It does not prove that “unobserved” pairs are true negatives.
- It does not prove that pre-trained language models are temporally clean.
- It does not prove biological validity.
- It does not replace manual inspection of a sample of folds.

The audit reduces mechanical leakage; it cannot eliminate conceptual leakage.
