# Gate 2 report — splits behave (use only if invoked)

**When to use:** only if a split looks unstable, leakage is suspected, or a results table is in doubt.  
**Date:**  
**Decision:** pending / pass / fail  
**Owner:**  

## Artifacts

| Split | Version | K | Repeats | Manifest SHA-256 | Audit passed |
|---|---|---:|---:|---|---|
| random |  |  |  |  |  |
| disease_heldout |  |  |  |  |  |
| family_heldout |  |  |  |  |  |
| cancer_heldout |  |  |  |  |  |
| degree_matched |  |  |  |  |  |
| temporal |  |  |  |  |  |
| temporal_cold |  |  |  |  |  |

## Hard checks

| Check | Result | Notes |
|---|---|---|
| A1 pair disjointness |  |  |
| A2 disease disjointness |  |  |
| A3 family disjointness |  |  |
| A4 degree-matched entity disjointness |  |  |
| A5 test cancer absent from train |  |  |
| A6 DOID closure |  |  |
| A7–A8 temporal order |  |  |
| A9 duplicates |  |  |
| A10 empty partitions |  |  |
| A11 test positives |  |  |
| A12 degree SMD |  |  |
| A14 negatives not in positive union |  |  |
| A15 test nodes isolated |  |  |

## Diagnostics

- Minimum test positives per disease:  
- Minimum test diseases per fold:  
- Maximum degree SMD:  
- Diseases removed by cancer closure:  
- Temporal test positives per cutoff:  
- Missing-year rows excluded:  

## Manual inspection

- Fold inspected:  
- Unexpected patterns:  

## Decision (only if invoked)

- [ ] Pass: freeze splits and continue.
- [ ] Fix the generator and re-run.
- [ ] Drop the offending split.
- [ ] Stop and rescope.

**Notes:**
