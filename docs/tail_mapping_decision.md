# Tail_919: judge v1 or map independently?

## Recommendation

**Map `tail_919` independently.** Do not show `v1_final_doid` / `v1_final_name`.

Why:

- In the tail, v1 usually has **no DOID** (MESH or LOCAL only). A “correct/incorrect”
  judgment against a blank suggestion is semantically confusing.
- The tail is a discovery task: does an acceptable DOID exist?
- Independent mapping avoids confirmation bias and gives a clean human-only label.

Use this vocabulary for `tail_919`:

| Value | Meaning |
|---|---|
| `mapped` | an acceptable DOID exists; put it in `human_doid` |
| `unmapped` | no suitable DOID exists |
| `ambiguous` | two or more defensible DOIDs; do not guess |

Do **not** use `correct` / `incorrect` for `tail_919`.

## What about auto_839?

For `auto_839`, you have two honest options:

1. **Independent mapping of a 20% stratified sample** (about 168 rows), same
   `mapped/unmapped/ambiguous` vocabulary. Report it as a sample.
2. **Judge v1 for all 839** — but that is a validation task, not independent
   mapping. If you do this, add `v1_final_doid` / `v1_final_name`, use
   `correct/incorrect/unmapped/ambiguous`, and disclose that v1 was shown.

Recommended: independent 20% sample. Do not call the remaining 80% human-reviewed.

## What about 757 and 99?

Those are already **judge-v1** tasks, which is appropriate: v1 has a DOID, and the
question is whether it is acceptable. Keep them as `mapped` / `ambiguous` /
`unmapped`; `mapped` means you accept the v1 DOID.

## Manuscript wording

Tail:

> “The unreviewed tail was mapped independently from the raw disease strings.”

Auto sample:

> “A stratified 20% sample of auto-exact mappings was independently reviewed; the
> remaining auto-exact mappings are reported as not human-reviewed.”

Do not pool the tail discovery rate with the 99-row precision estimate.
