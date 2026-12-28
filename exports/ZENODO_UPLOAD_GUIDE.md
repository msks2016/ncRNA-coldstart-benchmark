# Zenodo upload guide — compact release

## Upload this file

`COLD-AUDIT_v1.2_compact_public.tar.gz` (~15 MB)

SHA-256: `ae4b8f97fbf5947ffb6f5ae37a1d6cde823cb645955b9a48d7d119888b2ffa9e`

It contains code, protocol, audited split manifests, entity assignments where available, processed outputs, final tables and figures. It excludes raw third-party inputs and all multi-GB `assignments.csv` candidate-level matrices.

## Do not upload publicly

- `exports/coldstart_splits_v1.2-full-grid.tar.gz` (~768 MB) — contains third-party raw files and full candidate-level matrices.
- `splits/v1.1/*/assignments.csv` — the multi-GB candidate-level files.

## Record actions

1. In Zenodo, open the concept record 10.5281/zenodo.24195104 and choose **New version**.
2. Upload the compact tarball; keep the compact metadata from `deployment/zenodo_metadata_compact.json` (adjust access as below).
3. If **no files** should be public before acceptance: set the compact version to **Embargoed** or **Restricted**, and share a private link with editors/reviewers.
4. The current public record (v1.1.1, 331 MB) and any earlier version are separate public versions: open each and set access to **Restricted/Embargoed** if you do not want them public.
5. Keep the 768 MB full-grid archive off Zenodo. If an editor requests the candidate-level matrices, share a derived-only archive privately; raw HMDD/LncRNADisease/CircR2Disease/miRBase/GENCODE files should not be redistributed unless their licences allow it.
6. The concept DOI will resolve to the latest version; no need to change the DOI in the manuscript if the new version is published.

## Current verified status

I checked `https://zenodo.org/api/records/24281376` on 2026-12-28:

- version: v1.1.1
- files: one 331 MB archive
- access: Open
- concept DOI: 10.5281/zenodo.24195104
