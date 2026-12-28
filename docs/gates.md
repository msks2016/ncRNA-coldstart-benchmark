# Contingency gate checklists

This project runs the plan in order. Gates 1–3 are **not mandatory stage gates** and do not require permission to proceed. They are diagnostic checklists to invoke only when a go/no-go decision is blocked or a result looks implausible.

If a checkpoint is invoked, treat it as pass/fail with evidence. Otherwise, keep moving.

---

## Design baseline (not a gate)

- [x] Primary question and claim written down.
- [x] Scope: miRNA + lncRNA primary; circRNA stress test.
- [x] Data sources and version policy named.
- [x] Split families defined.
- [x] Leakage invariants defined.
- [x] Model list and tuning-budget rule defined.
- [x] Metrics and statistical tests defined.
- [x] Contingency criteria defined.
- [ ] Project lead confirms open decisions in `docs/decision_log.md`.
- [ ] Compute environment confirmed.

**Evidence:** `docs/protocol.md`, this file, `docs/leakage_audit.md`.

---

## Gate 1 — use only if harmonization blocks

### Inputs

- HMDD v4 export.
- LncRNADisease v3 export.
- circR2Disease v2 export.
- DOID OBO release.
- Optional MNDR v3 export.
- Two human curators.

### Tasks

- [ ] Pin versions, download dates, URLs, licenses, and file hashes.
- [ ] Parse disease names and source identifiers.
- [ ] Normalize names and generate DOID candidates.
- [ ] Double-curate every distinct disease string.
- [ ] Adjudicate disagreements and record rationale.
- [ ] Compute coverage, ambiguity rate, and Cohen's kappa.
- [ ] Freeze `disease_mapping_v1.csv` and hash it.
- [ ] Collapse associations to unique pairs; keep provenance.
- [ ] Freeze `associations_v1` and hash it.

### Pass criteria

| Criterion | Threshold |
|---|---|
| Distinct disease-string mapping coverage | ≥85% (target 90%) |
| Ambiguous after adjudication | <5% |
| Double-curated coverage | 100% of mapped strings |
| Inter-curator kappa | report; investigate <0.60 |
| Provenance for every mapped string | 100% |

### If invoked and failing

If coverage <85% after adjudication:

1. Diagnose whether the problem is concentrated in one source or one disease family.
2. Prefer the HMDD-only fallback if the full three-disease scope cannot be harmonized.
3. Rescope only if the fallback also fails.
4. Do not silently lower the coverage target.

**Evidence:** `data/curation/disease_mapping_v1.csv`, `docs/gate1_report.md`, hash manifest.

---

## Gate 2 — use only if splits look unstable or leakage is suspected

### Tasks

- [ ] Generate all split families with K=5 and 10 repeats.
- [ ] Run the automated leakage audit on every split.
- [ ] Manually inspect one fold per strategy.
- [ ] Check degree balance (SMD <0.10).
- [ ] Check minimum test positives per disease and per fold.
- [ ] Verify cancer ontology closure exclusion.
- [ ] Verify temporal ordering and missing-year handling.
- [ ] Freeze split artifacts and manifests.

### Pass criteria

- All hard leakage checks pass.
- No pair appears in more than one partition.
- No held-out entity appears in training for its split.
- No cancer-related ancestor/descendant remains in training for cancer splits.
- Temporal train years are all ≤ cutoff − gap; test years are all > cutoff.
- Degree SMD <0.10 for degree-matched splits.
- Every test fold has ≥50 positives and ≥10 diseases (pre-register; adjust only before looking at model results).
- Repeated partitions have stable sizes and label balance.

### If invoked and failing

Fix the generator or drop the offending split. A failed split cannot appear in a results table. If every cold-start split fails, that is a real blocker; then decide whether to rescope.

**Evidence:** `splits/v1.0/*/audit.json`, `docs/gate2_report.md`.

---

## Gate 3 — use only if the pilot result is ambiguous

### Pilot runs

- One content baseline (ridge or gradient boosting).
- One warm-start matrix-completion baseline.
- One inductive GNN.

All under the same outer splits, negative sampler, and tuning budget.

### Questions

1. Is there a stable cold-start drop relative to random?
2. Is the content baseline competitive?
3. Is the result explained by degree or class imbalance?
4. Does the warm-start MC fail only because it cannot score cold entities (expected), or does an inductive variant also fail?

### Pass criteria

- At least one cold-start split shows a stable, interpretable drop (paired CI excludes zero; same direction in ≥8/10 seeds).
- Content baseline is within the pre-specified margin of the best graph model, or better.
- The drop is not an artifact of degree/class imbalance or leakage.

### If invoked and the story is weak

If there is no stable drop or the content baseline is not competitive, the paper becomes a weaker robustness/negative benchmark. Decide explicitly whether that is worth two more months. Do not reframe a null result as a positive claim.

**Evidence:** `docs/gate3_report.md`, pilot results table, audit hashes.

---

## Weekly operating rhythm

- Monday: freeze the week's deliverable and acceptance criteria.
- Wednesday: check halfway; escalate only if a checkpoint is invoked and failing.
- Friday: write a one-line progress note with evidence, hashes, and next action.
- Never change a split after seeing test results; create a new version instead.

## Coverage waiver (v1.1-provisional)

**Date:** 2026-11-12.
**Scope:** v1.1-provisional only.

The DOID distinct-string coverage in v1.1 is **64.5%**, below the 85%
gate defined above. This is an **explicit waiver** for v1.1-provisional
use, not a silent lowering of the gate.

**Justification.** The completion of the 2,723-string human review and
the round-2 reconciliation lifted coverage from 58.7% (v1.0) to 64.5%
(v1.1) — an increase of **+5.8 percentage points**. The remaining gap to
85% is dominated by HMDD MeSH terms for broad categories (e.g.
`Neoplasms`, `Arrhythmias, Cardiac`, `Hernia`) that have no single DOID
node; a further increase requires broadening the DOID candidate set
beyond the current exact/synonym/broader/narrower search.

**Plan to reach 85%.** (a) Apply DOID parent-term expansion to the 330
`ambiguous` rows and the 637 `unmapped` rows that carry a specific MeSH
descriptor. (b) Evaluate whether a tier-aware coverage metric (MeSH
main tier vs DOID tier) is a more appropriate gate for the hybrid
analysis plan documented in `docs/analysis_plan_v1.md`. (c) If neither
reaches 85%, formalise a lower coverage gate with a documented power
analysis rather than silent acceptance.

**Effect on v1.1 use.** The 64.5% coverage is **publishable as
`v1.1-provisional`** provided (i) the reviewer of record and provenance
are correctly documented (§6a/§6b and `REVIEWER_B_ATTESTATION.md`),
(ii) the cancer endpoint is documented as §2a (238 ancestry-derived,
55-row override), and (iii) baseline results are reported with the
64.5% coverage explicitly stated in the Methods and Limitations.

**This waiver does not apply to `v1.1-frozen`.** A full freeze requires
either reaching 85% or a documented lower gate with power analysis.

