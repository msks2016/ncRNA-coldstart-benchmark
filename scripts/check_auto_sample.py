#!/usr/bin/env python3
"""Validate the 168-row auto_839 20% sample."""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {"mapped", "unmapped", "ambiguous"}


def main() -> int:
    path = ROOT / "data/curation/human_review_return/reviewer_A/auto_839_sample20.csv"
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    missing = []
    for row in rows:
        dec = row["human_decision"].strip().lower()
        if dec not in ALLOWED:
            missing.append(f"{row['raw_disease_name']}: human_decision")
        if dec == "mapped" and not row["human_doid"].strip():
            missing.append(f"{row['raw_disease_name']}: human_doid required")
        if dec in {"unmapped", "ambiguous"} and row["human_doid"].strip():
            missing.append(f"{row['raw_disease_name']}: human_doid must be blank")
        if not row["reviewer_id"].strip() or not row["reviewed_at"].strip():
            missing.append(f"{row['raw_disease_name']}: reviewer/date")
    if missing:
        print("INCOMPLETE")
        for item in missing[:20]:
            print(" -", item)
        return 1
    out = {"n": len(rows), "decisions": {k: sum(1 for r in rows if r["human_decision"].strip().lower() == k) for k in sorted(ALLOWED)}}
    (ROOT / "data/processed/auto_839_sample20_reviewed.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
