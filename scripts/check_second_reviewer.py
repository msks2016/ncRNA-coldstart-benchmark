#!/usr/bin/env python3
"""Validate reviewer B targeted sheets."""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/curation/second_reviewer"
MAPPING = {
    "precision_99_B.csv",
    "mapped_757_sample10_B.csv",
    "unmapped_208_sample10_B.csv",
    "tail_919_sample10_B.csv",
    "auto_839_sample10_B.csv",
}
ALLOWED_MAP = {"mapped", "unmapped", "ambiguous"}
ALLOWED_CANCER = {"cancer", "not_cancer", "not_applicable", "ambiguous"}


def read(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> int:
    counts = {}
    problems = []
    for path in sorted(BASE.glob("*_B.csv")):
        rows = read(path)
        done = 0
        for row in rows:
            name = row.get("raw_disease_name", "?")
            ok = bool(row.get("reviewer_id", "").strip() and row.get("reviewed_at", "").strip())
            dec = row.get("human_decision", "").strip().lower()
            if path.name in MAPPING:
                ok = ok and dec in ALLOWED_MAP
                doid = row.get("human_doid", "").strip()
                if dec == "mapped":
                    ok = ok and bool(doid)
                if dec in {"unmapped", "ambiguous"}:
                    ok = ok and not doid
            elif path.name == "cancer_55_B.csv":
                # The label is the primary decision; human_decision is optional here.
                ok = ok and row.get("human_cancer_label", "").strip().lower() in ALLOWED_CANCER
                ok = ok and row.get("human_sensitivity_label", "").strip().lower() in {"neoplasm", "not_neoplasm"}
            elif path.name == "blockers_16_B.csv":
                ok = ok and dec in {"mapped", "unmapped", "ambiguous", "keep_mapping"}
                if dec in {"mapped", "keep_mapping"}:
                    ok = ok and bool(row.get("human_doid", "").strip())
            if ok:
                done += 1
            else:
                problems.append(f"{path.name}: {name}")
        counts[path.name] = {"rows": len(rows), "done": done}
    out = {"all_complete": not problems, "counts": counts, "problems": problems[:30]}
    (ROOT / "data/processed/second_reviewer_completion.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
