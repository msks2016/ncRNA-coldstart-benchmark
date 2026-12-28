#!/usr/bin/env python3
"""Create a blank 757-row human double-curation sheet for the 965 review."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    review = pd.read_csv(ROOT / "data/curation/review_965_consolidated.csv", dtype=str, keep_default_na=False)
    mapped = review[review["review_decision"] == "mapped"].copy()
    mapping = pd.read_csv(ROOT / "data/interim/disease_mapping_v1.0.csv", dtype=str, keep_default_na=False)
    mapping = mapping.set_index("raw_disease_name")
    mapped["v1_concept_id"] = mapped["raw_disease_name"].map(mapping["concept_id"]).fillna("")
    mapped["v1_final_name"] = mapped["raw_disease_name"].map(mapping["final_name"]).fillna("")
    out = pd.DataFrame({
        "raw_disease_name": mapped["raw_disease_name"],
        "v1_review_doid": mapped["review_doid"],
        "v1_mapping_relation": mapped["mapping_relation"],
        "v1_concept_id": mapped["v1_concept_id"],
        "v1_final_name": mapped["v1_final_name"],
        "human_decision": "",
        "human_doid": "",
        "human_relation": "",
        "human_notes": "",
        "reviewer_id": "",
        "reviewed_at": "",
    }).sort_values("raw_disease_name")
    path = ROOT / "data/curation/mapped_double_curation_757.csv"
    out.to_csv(path, index=False)
    summary = {
        "mapped_rows": int(len(out)),
        "blank_human_fields": True,
        "file": str(path.relative_to(ROOT)),
        "note": "All 757 mapped strings need independent human review; 0 done at v1 freeze.",
    }
    (ROOT / "data/processed/double_curation_757_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
