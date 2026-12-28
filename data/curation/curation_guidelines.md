# Disease mapping and double-curation guidelines

**Goal:** map every distinct raw disease string in HMDD, LncRNADisease, circR2Disease (and optionally MNDR) to one DOID node, with a reproducible audit trail.

This is the Gate 1 bottleneck. The AI can generate candidates and normalize strings; it cannot be the two independent human curators required for the publication audit.

---

## 1. Unit of curation

Curate **distinct raw disease strings per source**, not every association row. Attach the final mapping back to all rows with that string.

Example: if HMDD contains “lung cancer” 400 times, it is one curation unit.

---

## 2. Preprocessing

For each raw string:

1. Preserve the exact raw string in `raw_disease_name`.
2. Apply Unicode NFKC normalization.
3. Trim whitespace and trailing punctuation.
4. Create `normalized_name`: lowercase, collapse whitespace, standardize hyphens/slashes.
5. Do **not** delete clinically meaningful qualifiers (“early”, “metastatic”, “non-small cell”) during matching.
6. Do **not** expand abbreviations unless the source or a cited ontology synonym supports the expansion.
7. If the source provides a MeSH ID, record it; do not discard it.

---

## 3. Candidate generation

Generate up to three candidates per string:

1. Exact match to a DOID primary name.
2. Exact match to a DOID exact synonym.
3. Match through a MeSH xref if the source provides a MeSH ID and DOID has an equivalent xref.
4. Ontology-aware string similarity for the remaining strings.
5. Manual search in the DOID browser for the remainder.

Record the candidate DOID, candidate name, and score. Scores are aids, not decisions.

---

## 4. Decision categories

| Decision | Meaning |
|---|---|
| `mapped` | Exactly one DOID is correct and sufficiently specific. |
| `ambiguous` | Two or more DOIDs are plausible and the source string does not disambiguate. |
| `unmapped` | No acceptable DOID exists, or the string is not a disease. |

### Specificity rule

Prefer the **most specific** DOID supported by the source string.

- “non-small cell lung cancer” → a specific NSCLC DOID, not “lung cancer” and not “cancer”.
- “lung cancer” → the lung cancer DOID, not “cancer”.
- “cancer” → the broad cancer DOID only if the source truly provides no site/type.
- “diabetes” → do not silently choose type 1 or type 2; mark ambiguous unless the source specifies.
- “Alzheimer's disease” → the specific DOID, not “dementia”.

### No silent ontology collapse

Do not map a subtype to its parent to increase coverage. That creates label leakage in cancer-held-out analyses. If the source only supports the parent, map to the parent and record the evidence.

### Non-disease strings

Cell lines, drugs, phenotypes, “unclassified”, and free-text descriptions are `unmapped` unless the source explicitly treats them as diseases. Record them in the exclusion log.

---

## 5. Double curation

### Independence

- Curator 1 and Curator 2 review the same candidate table independently.
- They must not see each other's decisions before submitting.
- The adjudicator sees both decisions and the evidence.

### Required fields

Each curator records:

- curator ID;
- decision (`mapped`, `ambiguous`, `unmapped`);
- selected DOID (if mapped);
- confidence (1–3);
- short rationale.

### Adjudication

- If both curators agree on a mapped DOID, accept it.
- If they disagree, the adjudicator reviews the source string, ontology, and PMIDs, then records a final decision and reason.
- If the evidence is insufficient, mark `ambiguous` or `unmapped`; do not force a mapping to hit the coverage target.

### Agreement

Report Cohen's kappa on the mapped/unmapped/ambiguous decision and, separately, on the selected DOID for strings both curators mapped. Investigate kappa <0.60 before freezing.

---

## 6. Gate 1 metrics

Compute over distinct raw strings:

- **Coverage** = mapped / total.
- **Ambiguity rate** = ambiguous / total after adjudication.
- **Unmapped rate** = unmapped / total.
- **Double-curated rate** = strings with two independent curator records / total.
- **Exact agreement** = same final DOID / strings both mapped.
- **Cohen's kappa** for decision category.
- **Source-specific coverage** (HMDD, LncRNADisease, circR2Disease separately).

Pass: coverage ≥85% (target 90%), ambiguity <5%, double-curated 100% of mapped strings.

---

## 7. Freezing

- Write `disease_mapping_v1.csv`.
- Write `disease_mapping_v1.manifest.json` with source file hashes, DOID release, curator IDs, date, and row count.
- Freeze. Any correction creates `v1.1` with a changelog entry.
- Never edit a frozen mapping in place after model results are seen.

---

## 8. Common traps

- **Over-mapping** to increase coverage: creates false labels and ontology leakage.
- **Under-mapping** specific subtypes to a parent: hides heterogeneity and inflates cancer results.
- **Synonym drift**: “hepatocellular carcinoma” vs “liver cancer” vs “hepatic cancer” may map to different DOIDs; check the ontology.
- **MeSH/DOID mismatch**: a MeSH descriptor may correspond to a DOID parent; record the xref and the chosen specificity.
- **Duplicate strings with punctuation/case differences**: normalize before counting coverage.
- **Disease names containing species or cell-line context**: strip only if the disease concept is unchanged; otherwise mark ambiguous.
- **Using test-set PMIDs to decide mappings**: mapping is annotation, not label information, but document the evidence source. For temporal analyses, avoid using post-cutoff literature to justify a mapping that would not have existed then; run a sensitivity analysis if this is a concern.

---

## 9. Suggested audit table columns

See `disease_mapping_template.csv`. Keep one row per distinct source string. Add a separate `mapping_changelog.csv` for versioned corrections.
