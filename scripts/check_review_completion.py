#!/usr/bin/env python3
"""Check completion of all human review sheets."""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SHEETS = {
    "precision_99": {
        "path": "precision_99.csv",
        "decision": "human_decision",
        "allowed": {"correct", "incorrect", "ambiguous", "mapped", "unmapped"},
        "required": ["human_decision", "reviewer_id", "reviewed_at"],
    },
    "mapped_757": {
        "path": "mapped_757.csv",
        "decision": "human_decision",
        "allowed": {"confirm", "correct", "reject", "ambiguous", "mapped", "unmapped"},
        "required": ["human_decision", "reviewer_id", "reviewed_at"],
    },
    "unmapped_208": {
        "path": "unmapped_208.csv",
        "decision": "human_decision",
        "allowed": {"mapped", "unmapped", "ambiguous"},
        "required": ["human_decision", "reviewer_id", "reviewed_at"],
    },
    "tail_919": {
        "path": "tail_919.csv",
        "decision": "human_decision",
        "allowed": {"mapped", "unmapped", "ambiguous", "correct", "incorrect"},
        "required": ["human_decision", "reviewer_id", "reviewed_at"],
    },
    "auto_839": {
        "path": "auto_839.csv",
        "decision": "human_decision",
        "allowed": {"mapped", "unmapped", "ambiguous", "correct", "incorrect"},
        "required": ["human_decision", "reviewer_id", "reviewed_at"],
    },
    "cancer_55": {
        "path": "cancer_55.csv",
        "decision": "human_decision",
        "allowed": {"confirm", "correct", "reject", "ambiguous"},
        "required": ["human_cancer_label", "human_decision", "reviewer_id", "reviewed_at"],
    },
    "blockers_16": {
        "path": "blockers_16.csv",
        "decision": "human_decision",
        "allowed": {"mapped", "unmapped", "ambiguous", "keep_mapping"},
        "required": ["human_decision", "reviewer_id", "reviewed_at"],
    },
}


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default="data/curation/blind")
    args = parser.parse_args()
    base = ROOT / args.dir
    out = {}
    all_done = True
    for name, spec in SHEETS.items():
        path = base / spec["path"]
        if not path.exists():
            out[name] = {"status": "missing", "rows": 0}
            all_done = False
            continue
        with path.open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        done = 0
        problems = []
        for row in rows:
            values = [str(row.get(col, "")).strip() for col in spec["required"]]
            decision = str(row.get(spec["decision"], "")).strip().lower()
            if all(values) and decision in spec["allowed"]:
                done += 1
            else:
                if all(values):
                    problems.append(f"{row.get('raw_disease_name', '?')}: invalid decision {decision}")
        out[name] = {"status": "complete" if done == len(rows) else "incomplete", "rows": len(rows), "done": done, "problems": problems[:5]}
        all_done = all_done and done == len(rows)
    payload = {"all_complete": all_done, "sheets": out}
    (ROOT / "data/processed/human_review_completion.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0 if all_done else 1


if __name__ == "__main__":
    raise SystemExit(main())
