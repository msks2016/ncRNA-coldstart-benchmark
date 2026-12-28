# Ambiguous disease mappings — tie-break rule

This rule is applied consistently to every ambiguous mapping and recorded in
`data/curation/ambiguous_tiebreak.csv`.

## Rule order

1. **Exact name wins.** If one candidate's DOID primary name equals the source string (case/punctuation-insensitive), choose it.
2. **Ancestor/descendant pairs.** If one candidate is an ancestor of the other:
   - Broad source string (contains “Neoplasms”, “Disorders”, “Syndromes”, or is a plural/generic term) → choose the **broader** candidate.
   - Source names a specific subtype, grade, or malignancy → choose the **more specific** candidate.
   - Record the relation as `broader`, `narrower`, or `exact`.
3. **Sibling candidates.** If no candidate is an ancestor of another, do **not** choose. Keep the row `ambiguous` and send it to the reviewers.
4. **Neoplasm is not cancer.** Never map a broad “Neoplasms” string to “cancer” unless the source or a curator explicitly restricts it to malignant disease.
5. **No silent collapse.** A broad source mapped to a narrower target is flagged `narrower`; a specific source mapped to a broader target is flagged `broader`.

## Consequences

- Ambiguous rows are excluded from the auto-accepted set until adjudicated.
- The strict DOID sensitivity excludes `broader` and `narrower` mappings; the full DOID sensitivity includes them.
- The main MeSH tier uses the unified concept; ambiguity is resolved at the concept layer, not hidden by a second hierarchy.
