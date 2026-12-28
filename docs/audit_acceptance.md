# Audit acceptance criteria

A split is **passing** only when all hard checks pass. Soft checks are reported and can trigger a checkpoint, but do not silently pass.

## Hard checks

| ID | Criterion | Failure means |
|---|---|---|
| H1 | No pair occurs in more than one partition within a repeat/fold | split bug |
| H2 | No held-out entity ID occurs in training for disease/family/degree splits | cold-start leakage |
| H3 | For ontology-aware splits, no ancestor/descendant of a test disease is in training | ontology leakage |
| H3b | For closure splits, test/validation diseases are leaves; broad ancestors are training-only | closure design violated |
| H4 | Test nodes are absent from the training graph | graph leakage |
| H5 | Similarities/features are fit on training folds only | feature leakage |
| H6 | Temporal train years ≤ cutoff − gap; test years > cutoff | future leakage |
| H7 | A negative pair never occurs in the union of positive sources | false-negative leakage |
| H8 | No LOCAL disease ID is used as a held-out test disease in ontology-aware splits | cross-hierarchy leakage |
| H9 | Same disease concept is one ID across sources before splitting | duplicate-node leakage |
| H10 | Manifest hash matches the assignment file | artifact mismatch |

## Soft diagnostics

- Test positives per disease.
- Degree SMD for degree-matched splits.
- Cancer/non-cancer and ID-type mix.
- Missing-year rate.
- Singleton-family rate.
- Number of test diseases with <5 positives.

## Negative control

The audit must fail a deliberately leaky split. We use a real disease-heldout split and inject a new training pair that reuses a test disease. The expected failure is H2 (entity overlap), and likely H1 as well.

Run:

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_negative_control.py
```

The script writes `splits/negative_control/audit.json` and exits 0 only if the audit detected the leak.

## What the audit does not prove

- “Unobserved” does not mean “true negative.”
- A pre-trained language model may have seen future text.
- Single-curated disease mappings can still be wrong.
- Passing the audit does not prove biological validity.
