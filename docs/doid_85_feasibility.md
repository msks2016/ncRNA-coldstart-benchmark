# DOID 85% coverage — feasibility check

**Date:** 2026-11-12  
**Question:** can v1.1 reach 85% DOID distinct-string coverage without
fabricated mappings?

## Current state

- 2,723 strings.
- 1,756 mapped (64.5%).
- 637 unmapped.
- 330 ambiguous.
- 85% target = 2,315 mapped, i.e. **+559 strings**.

## How many unmapped/ambiguous strings have any DOID candidate?

| Class | Strings | With any DOID candidate | Without candidate |
|---|---:|---:|---:|
| ambiguous | 330 | 56 | 274 |
| unmapped | 637 | 107 | 530 |
| **total** | **967** | **163** | **804** |

Definitions: candidate = `mesh_doids`, `suggested_doid`, or `exact_doid`
non-empty in `disease_mapping_v1.1.csv`.

## Consequence

If **all 163** candidate strings were accepted, coverage would be:

```text
(1,756 + 163) / 2,723 = 70.5%
```

That is still **14.5 percentage points below 85%**.

To reach 85%, **559** strings must be added. At most 163 have even a weak DOID
candidate. The remaining **396 required strings** would have to be mapped to
something outside the current candidate set — a parent term, a root, or a
fabricated node.

## Why forced mapping is not defensible

The no-candidate set is dominated by concepts DOID does not model as diseases:

- Inflammation
- Fibrosis
- Hypoxia
- Wounds and Injuries
- Cardiotoxicity
- Reperfusion Injury
- Neuralgia
- Premature Birth
- Fetal Growth Retardation
- Keloid
- Sepsis (only specific bacterial sepsis exists)

Mapping these to `DOID:4` “Disease” or to an unrelated parent would reach a
number, not a valid benchmark. It would collapse disease distinctions and
corrupt the cold-start split.

A naive tree-prefix search confirms the risk: it maps
`Inflammation` → `bacterial sepsis`, `Neuralgia` → `intermediate coronary
syndrome`, `Wounds and Injuries` → `tendinitis`. These are not acceptable.

## Options

1. **Switch primary to MeSH.** MeSH covers the broad HMDD vocabulary; DOID is a
   sensitivity analysis. This is the scientifically strongest path.
2. **Accept 64.5% DOID with a waiver.** DOID remains a sensitivity; do not claim
   85%.
3. **Manual DOID curation of 804 strings.** Likely 4–8 weeks and still may not
   reach 85%; many terms are not DOID diseases.
4. **Add a broader ontology (MONDO) as a secondary mapping.** Changes the study
   definition and requires a new review; not a quick fix.

## Recommendation

**Do not force 85% DOID coverage.** For Briefings in Bioinformatics or
Bioinformatics, the defensible design is:

- **primary: MeSH tier**;
- **DOID: sensitivity, 64.5% distinct coverage explicitly stated**;
- record-weighted DOID coverage 89.4% reported alongside.

If DOID must be primary, the paper needs a new ontology or a long manual
curation project; parent-term expansion alone cannot reach 85% honestly.
