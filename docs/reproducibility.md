# Reproducibility and hash verification (v1.0-provisional)

## Release

- Label: **v1.0-provisional (AI-assisted)**
- Archive: `exports/coldstart_splits_v1.0-provisional-ai-assisted.tar.gz`
- Archive SHA-256: recorded in `data/processed/RELEASE_v1.json` (outside the archive).
- Manifest: `splits/v1.0/MANIFEST.json`
- Manifest SHA-256: `f91213dd83bdca5cf0a15843b93913ce8ef9f974c58f2aff20dacbeac0099039`

## Independent hash check

`data/processed/HASH_VERIFICATION_v1.json` was produced by a direct `hashlib`
pass over every split file, not by `freeze_v1.py`. All 11 splits passed.

To re-run:

```bash
python3 - <<'PY'
import csv, hashlib
for r in csv.DictReader(open("splits/v1.0/SPLIT_INDEX_v1.csv")):
    for field, path in [
        ("assignment_sha256", r["path"] + "/assignments.csv"),
        ("audit_sha256", r["path"] + "/audit.json"),
        ("manifest_sha256", r["path"] + "/manifest.json"),
    ]:
        got = hashlib.sha256(open(path, "rb").read()).hexdigest()
        assert got == r[field], (r["split"], field)
print("all split hashes OK")
PY
```

## Verify licensed raw inputs

Raw data are not redistributed. If you obtained the same source files, verify
byte identity with:

```bash
make verify-raw
```

This writes `data/processed/RAW_INPUT_VERIFICATION.json`. Current result:
6/6 files match `data/raw/MANIFEST.json`; no failures.

## Clean checkout

A clean checkout of the **code** can be made from the repository, but the raw
licensed data are not redistributed. Reproducing the data layer requires:

- HMDD v4
- LncRNADisease v3
- CircR2Disease v2
- DOID release 2026-10-29
- MeSH tree numbers
- PubMed years

The current workspace has no committed release tag; the release descriptor and
manifest are the hash-pinned record.

## Tests

```bash
make test
```

24/24 pass at v1.0-provisional.

## Pre-model plans

- `docs/analysis_plan_v1.md` — SHA-256 `efe2dc7a42a6366e765c72b66d84d9188147836c607ded3b0e0fdc5371b1820f`
- `docs/canary_protocol_v1.md` — SHA-256 `0e47ccc277ecf94f405644c8c853db7533ddc350168f5e9421a32443cf238bc3`

## AI assistance

Methods must name the AI-assisted review and the model/version (DeepSeek Harness
agent), and must not describe the 965 review as human double curation.
