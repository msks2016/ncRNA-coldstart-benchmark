#!/usr/bin/env python3
"""Verify pair deduplication after disease-concept unification."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    records = pd.read_csv(ROOT / "data/interim/records_long.csv", dtype=str, keep_default_na=False)
    mapping = pd.read_csv(ROOT / "data/interim/disease_mapping_v0.csv", dtype=str, keep_default_na=False)[
        ["raw_disease_name", "concept_id"]
    ]
    merged = records.merge(mapping, left_on="disease_name", right_on="raw_disease_name", how="left").fillna({"concept_id": ""})
    raw_pairs = merged[["ncrna_type", "ncrna_id", "disease_name"]].drop_duplicates()
    concept_pairs = merged[["ncrna_type", "ncrna_id", "concept_id"]].drop_duplicates()
    result = {
        "raw_name_pairs": int(len(raw_pairs)),
        "concept_pairs": int(len(concept_pairs)),
        "collapsed_pairs": int(len(raw_pairs) - len(concept_pairs)),
        "raw_strings_merged_into_shared_concepts": int(
            merged.groupby(["ncrna_type", "ncrna_id", "concept_id"])["disease_name"].nunique().gt(1).sum()
        ),
    }
    (ROOT / "data/processed/pair_dedup_report.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
