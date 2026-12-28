#!/usr/bin/env python3
"""Copy the completed 20% auto sample into the full 839-row sheet."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/curation/human_review_return/reviewer_A"
SAMPLE = BASE / "auto_839_sample20.csv"
FULL = BASE / "auto_839.csv"
OUT = BASE / "auto_839_prefilled.csv"


def main() -> int:
    sample = pd.read_csv(SAMPLE, dtype=str, keep_default_na=False)
    full = pd.read_csv(FULL, dtype=str, keep_default_na=False)
    fields = ["human_decision", "human_concept", "human_doid", "human_relation", "human_notes", "reviewer_id", "reviewed_at"]
    by_name = sample.set_index("raw_disease_name").to_dict("index")
    filled = 0
    for idx, row in full.iterrows():
        hit = by_name.get(row["raw_disease_name"])
        if hit:
            for field in fields:
                full.at[idx, field] = hit.get(field, "")
            filled += 1
    full.to_csv(OUT, index=False)
    summary = {"full_rows": len(full), "prefilled_from_sample": filled, "remaining": len(full) - filled, "file": str(OUT.relative_to(ROOT))}
    (ROOT / "data/processed/auto_839_prefill_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
