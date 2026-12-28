#!/usr/bin/env python3
"""Create a 99-row human review sheet for the auto-exact precision stratum."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    df = pd.read_csv(ROOT / "data/curation/review_sample_200_joined.csv", dtype=str, keep_default_na=False)
    stratum = df[
        df["match_method"].eq("exact")
        & df["review_status"].eq("auto")
        & df["in_top100"].str.lower().eq("false")
    ].copy()
    out = pd.DataFrame({
        "raw_disease_name": stratum["raw_disease_name"],
        "primary_source": stratum["primary_source"],
        "n_records_total": stratum["n_records_total"],
        "v1_final_doid": stratum["final_doid"],
        "v1_final_name": stratum["final_name"],
        "v1_concept_id": stratum["concept_id"],
        "v1_mapping_relation": stratum["mapping_relation"],
        "ai_review_decision": stratum["review_decision"],
        "ai_review_doid": stratum["review_doid"],
        "human_decision": "",
        "human_doid": "",
        "human_notes": "",
        "reviewer_id": "",
        "reviewed_at": "",
    }).sort_values("raw_disease_name")
    path = ROOT / "data/curation/precision_99_human_review.csv"
    out.to_csv(path, index=False)
    summary = {
        "n": int(len(out)),
        "stratum": "auto-exact outside top100",
        "file": str(path.relative_to(ROOT)),
        "note": "AI review is not human precision. Fill human_decision before using the 98.0% label as human precision.",
    }
    (ROOT / "data/processed/precision_99_human_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
