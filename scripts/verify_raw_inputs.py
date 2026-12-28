#!/usr/bin/env python3
"""Verify the SHA-256 hashes of the licensed raw inputs.

Raw data are not redistributed. Other researchers who obtained the same source
files can run this against data/raw/MANIFEST.json and confirm byte identity.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/raw/MANIFEST.json"
OUT = ROOT / "data/processed/RAW_INPUT_VERIFICATION.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    results = []
    failed = []
    for item in manifest["files"]:
        path = ROOT / item["path"]
        row = {"name": item.get("name", ""), "path": item["path"], "expected_sha256": item["sha256"]}
        if not path.exists():
            row.update({"status": "missing", "actual_sha256": "", "actual_bytes": None})
            failed.append(row)
        else:
            actual = sha256(path)
            actual_bytes = path.stat().st_size
            ok = actual == item["sha256"] and actual_bytes == item.get("bytes", actual_bytes)
            row.update({"status": "ok" if ok else "mismatch", "actual_sha256": actual, "actual_bytes": actual_bytes})
            if not ok:
                failed.append(row)
        results.append(row)
    payload = {
        "manifest": str(MANIFEST.relative_to(ROOT)),
        "manifest_sha256": sha256(MANIFEST),
        "checked": len(results),
        "failed": len(failed),
        "all_ok": not failed,
        "files": results,
        "note": "Raw data are licensed and not redistributed; this checks local copies.",
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
