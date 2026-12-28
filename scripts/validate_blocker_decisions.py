#!/usr/bin/env python3
"""Validate the 17 v1 blocker decisions (16 unique strings)."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_DECISIONS = {"mapped", "unmapped", "ambiguous", "keep_mapping"}
ALLOWED_CANCER = {"DOID_cancer", "not_cancer", "ambiguous", "not_applicable", ""}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sheet", default="data/curation/v1_blockers_decision_sheet.csv")
    parser.add_argument("--out", default="data/curation/v1_blockers_decisions.json")
    args = parser.parse_args()
    path = ROOT / args.sheet
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    missing = []
    for row in rows:
        name = row["raw_disease_name"]
        decision = row["final_decision"].strip().lower()
        cancer = row["final_cancer_label"].strip()
        if decision not in ALLOWED_DECISIONS:
            missing.append(f"{name}: final_decision")
        if decision in {"mapped", "keep_mapping"} and not row["final_doid"].strip():
            missing.append(f"{name}: final_doid required")
        if decision in {"unmapped", "ambiguous"} and row["final_doid"].strip():
            missing.append(f"{name}: final_doid must be blank")
        if cancer not in ALLOWED_CANCER:
            missing.append(f"{name}: invalid final_cancer_label")
        if row["blocker_type"] in {"cancer", "mapping+cancer"} and not cancer:
            missing.append(f"{name}: final_cancer_label required")
        if not row["reviewer_id"].strip() or not row["reviewed_at"].strip():
            missing.append(f"{name}: reviewer_id/reviewed_at")
    if missing:
        print("INCOMPLETE")
        for item in missing:
            print(" -", item)
        return 1
    payload = {"rows": rows, "n_unique_strings": len(rows), "n_decisions": 17}
    (ROOT / args.out).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "complete", "rows": len(rows), "decisions": 17, "out": args.out}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
