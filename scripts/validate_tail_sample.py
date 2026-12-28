#!/usr/bin/env python3
"""Validate the 200-string tail human-curation sample."""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {"correct", "incorrect", "unmapped", "ambiguous"}


def main() -> int:
    path = ROOT / "data/curation/tail_sample_200_v1.csv"
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    missing = []
    for row in rows:
        name = row["raw_disease_name"]
        decision = row["review_decision"].strip().lower()
        if decision not in ALLOWED:
            missing.append(f"{name}: review_decision")
        if decision == "incorrect" and not (row["review_concept"].strip() or row["review_doid"].strip()):
            missing.append(f"{name}: correction required")
        if row["review_doid"].strip() and not row["review_doid"].strip().upper().startswith("DOID:"):
            missing.append(f"{name}: review_doid must start with DOID:")
        if not row["reviewer_id"].strip() or not row["reviewed_at"].strip():
            missing.append(f"{name}: reviewer_id/reviewed_at")
    if missing:
        print("INCOMPLETE")
        for item in missing:
            print(" -", item)
        return 1
    summary = {
        "n": len(rows),
        "decisions": {k: sum(1 for r in rows if r["review_decision"].strip().lower() == k) for k in sorted(ALLOWED)},
        "new_doids": sum(1 for r in rows if r["review_doid"].strip()),
    }
    (ROOT / "data/processed/tail_sample_200_reviewed_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
