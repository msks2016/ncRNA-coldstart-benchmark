# Public release and Zenodo deployment

This repository is public:

https://github.com/msks2016/ncRNA-coldstart-benchmark

## Zenodo archive

The full-grid release is:

```text
exports/coldstart_splits_v1.2-full-grid.tar.gz
SHA-256: f56a15bf8c91abecba8ef507665524d976e2685b774a438b229bd3db0788ceca
```

Upload it as a **new version** of the existing Zenodo record under concept DOI `10.5281/zenodo.24195104`. After publication, the concept DOI resolves to the new version. The previous v1.1.1 archive does not contain the final seed/repeat/fold grid.

Metadata: `deployment/zenodo_metadata.json`. Upload helper: `deployment/upload_to_zenodo.py` (requires `ZENODO_TOKEN`).

Do not commit the archive to git; it exceeds the GitHub file-size limit.
