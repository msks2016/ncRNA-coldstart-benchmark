# Reconciliation rules — round 2

> **Status: superseded (2026-11-12).** This sheet records the strict-DOID rules
> used before the primary cancer endpoint was amended: `cancer = DOID descendant
> of DOID:162`, with MDS/MPN counted as cancer. The post hoc amendment
> (invasive/solid malignancy; MDS/MPN excluded) is documented in
> `docs/reconciliation_rules_round2.md`. This file is kept as the v0 record for
> audit; do not cite it as the current endpoint.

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
