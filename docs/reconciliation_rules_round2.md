# Reconciliation rules — round 2

These rules must be fixed before merging reviewer A and B.

## Mapping categories

- **mapped**: one DOID directly represents the source, either exact/synonym or an
  acceptable broader/narrower relation.
- **unmapped**: no single DOID represents the source. Only subtype-specific or
  unrelated nodes exist.
- **ambiguous**: two or more DOIDs are equally defensible for the source and the
  string does not resolve between them.

Examples:

- `Arrhythmias, Cardiac` → **unmapped** (only specific arrhythmia subtypes).
- `Genital Neoplasms, Female` → **ambiguous** (female reproductive organ cancer
  vs benign neoplasm; both defensible).
- `Hernia` → **unmapped** (only site-specific hernia subtypes).
- `Neoplasms` → **mapped** to `DOID:14566` (broader neoplasm node, not cancer).

This resolves most A/B disagreements where A used `ambiguous` and B used
`unmapped` for broad categories with no single DOID.

## Cancer categories

Primary binary endpoint:

- **cancer**: a DOID descendant of `DOID:162`.
- **not cancer**: everything else, including `not_cancer` and `not_applicable`.

Three-class labels are retained for description:

- `cancer`
- `not_cancer`
- `not_applicable` (broad category or no single cancer status)

`not_cancer` and `not_applicable` must be collapsed to **not cancer** in the
binary analysis. Report the three-class distribution separately.

MDS/MPN:

- `DOID:0050908` and `DOID:4960` are under `DOID:162`; under the strict DOID
  definition they are **cancer**.
- If the study wants “invasive/solid malignancy only,” define that endpoint
  separately and exclude MDS/MPN explicitly. Do not mix definitions.

Mesothelioma:

- Use `DOID:1790` malignant mesothelioma; label **cancer**.

## Kappa reporting

Report:

1. three-category kappa (`mapped` / `unmapped` / `ambiguous`);
2. binary kappa (`any acceptable DOID` vs `no DOID`);
3. exact DOID agreement among both-mapped rows;
4. raw agreement alongside kappa.

Do not report only the three-category kappa. It is sensitive to the
ambiguous/unmapped boundary.

## Adjudication

For each row in `data/curation/reconciliation_round2.csv`:

1. read both decisions and notes;
2. apply the definitions above;
3. if still undecided, use a third adjudicator;
4. fill `final_decision`, `final_doid`, `final_cancer_label`, `adjudicator`,
   `reviewed_at`, `notes`.

No row should be resolved by majority without checking the ontology.

## Primary cancer endpoint (declared 2026-11-12 — post hoc amendment)

**Timing and provenance.** The endpoint below was changed on **2026-11-12**,
after the A/B disagreement set had been inspected. The earlier rule sheet
(`docs/reconciliation_rules_round2_v0.md`) specified the strict DOID endpoint:
`cancer = DOID descendant of DOID:162`, with MDS/MPN counted as cancer. This is
therefore a **post hoc amendment, not a pre-specification**. It is recorded
here, with the v0 sheet retained as the historical record for audit, so that the change and its
justification are visible rather than presented as prior design.

Primary endpoint for the benchmark: **invasive / solid malignancy only**.

- `cancer` = invasive solid tumour, or an accepted haematological
  malignancy other than MDS/MPN (e.g. AML, lymphoma, myeloma).
- `not cancer` = everything else, including MDS/MPN.
- Rationale: the benchmark's downstream data (ncRNA–disease associations
  from HMDD / LncRNADisease / CircR2Disease) is dominated by solid tumours
  and by haematological malignancies for which ncRNA association data is
  routinely available; MDS/MPN are data-sparse in these sources, so
  including them in the primary cancer class would inflate the positive
  set with entities that have no corresponding ncRNA evidence.

### MDS/MPN treatment

- `DOID:0050908` (myelodysplastic syndrome) and `DOID:4960` (bone marrow
  cancer) are **descendants of `DOID:162`** under strict DOID.
- Under the primary endpoint above they are labelled **`not cancer`**.
- A **strict-DOID sensitivity endpoint** (MDS/MPN included as cancer) is
  also computed and reported in `Supplementary Table S2` so that the
  choice is visible and reversible.

### Effect on the 72-row reconciliation

- `cancer_55 / Myelodysplastic Syndromes` → `final_cancer_label = not_cancer`
- `cancer_55 / Myeloproliferative Disorders` → `final_cancer_label = not_cancer`
- Both rows carry a note explaining that strict DOID would classify them
  as cancer; the sensitivity endpoint reverses this label.

## Decision schema (task-dependent `final_decision`)

`final_decision` is **not a single vocabulary across all 72 rows**; it is
task-dependent and must be read with the `task` column:

| `task` | `final_decision` vocabulary | Authoritative label column |
|---|---|---|
| `precision`, `mapped_757`, `unmapped_208`, `tail_919`, `auto_839`, `blockers_16` | `mapped` / `unmapped` / `ambiguous` | `final_decision` + `final_doid` |
| `cancer_55` | `cancer` / `not_cancer` (mirrors `final_cancer_label`) | `final_cancer_label` |

For `cancer_55` rows, `final_cancer_label` is the decision of record and
`final_decision` mirrors it so that no row is blank. `final_cancer_label` is
blank for the 64 mapping rows by design (it is not applicable there); it is not
a missing value.

## Change history and kappa status

1. **Strict-DOID rules (v0).** `docs/reconciliation_rules_round2_v0.md`:
   `cancer = DOID descendant of DOID:162`; MDS/MPN are cancer.
2. **Post hoc endpoint change (2026-11-12).** After inspecting the A/B
   disagreements, the primary endpoint was changed to invasive/solid malignancy
   with MDS/MPN excluded. The change is recorded in the section above. It is
   justified by the data sparsity of MDS/MPN in HMDD/LncRNADisease/
   CircR2Disease, **not** by which endpoint produced a higher kappa. Strict DOID
   is retained as the sensitivity endpoint.
3. **Kappa semantics.** Pre-adjudication kappa is the inter-rater reliability
   statistic. Post-adjudication kappa is a **consensus** check after the
   reconciliation forced agreement, and is not an independent reliability
   estimate. See `data/processed/second_reviewer_kappa_report.json`.

