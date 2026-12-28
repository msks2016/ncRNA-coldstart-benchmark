#!/usr/bin/env python3
"""Build the mapping review plan, random sample, and 95%-coverage cutoff."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    m = pd.read_csv(ROOT / "data/interim/disease_mapping_v0.csv", dtype=str, keep_default_na=False)
    m["n_records_total"] = pd.to_numeric(m["n_records_total"], errors="coerce").fillna(0).astype(int)
    for col in ["n_HMDD", "n_LncRNADisease", "n_CircR2Disease"]:
        m[col] = pd.to_numeric(m[col], errors="coerce").fillna(0).astype(int)
    m["primary_source"] = m[["n_HMDD", "n_LncRNADisease", "n_CircR2Disease"]].idxmax(axis=1).str.replace("n_", "", regex=False)
    m["coarse_method"] = np.where(
        m["match_method"].eq("exact"), "exact", np.where(m["match_method"].str.contains("mesh"), "mesh", "other")
    )
    m = m.sort_values(["n_records_total", "raw_disease_name"], ascending=[False, True]).reset_index(drop=True)
    m["cumulative_record_coverage"] = m["n_records_total"].cumsum() / max(m["n_records_total"].sum(), 1)
    top_names = set(m.head(100)["raw_disease_name"])
    m["in_top100"] = m["raw_disease_name"].isin(top_names)

    def subtype(row) -> str:
        if row["match_method"] != "exact":
            return "nonexact"
        raw = str(row["raw_disease_name"]).strip().lower()
        target = str(row["final_name"] or row["mesh_label_canonical"]).strip().lower()
        return "identical" if raw == target else "synonym"

    m["match_subtype"] = m.apply(subtype, axis=1)

    top = m.head(100).copy(); top["review_stratum"] = "top100"
    non = m[m["match_method"].ne("exact")].copy(); non["review_stratum"] = "nonexact"

    pool_parts = []
    for _, group in m.groupby(["primary_source", "coarse_method"]):
        pool_parts.append(group.sample(frac=1, random_state=20261107))
    pool = pd.concat(pool_parts).drop_duplicates("raw_disease_name")
    sample = pool.sample(n=min(200, len(pool)), random_state=20261107).copy()
    sample["review_stratum"] = "random200"

    plan = pd.concat([top, non, sample]).drop_duplicates("raw_disease_name").copy()
    priority = m[m["cumulative_record_coverage"] <= 0.95].copy()
    priority["review_stratum"] = "priority95"

    columns = [
        "raw_disease_name", "primary_source", "n_records_total", "cumulative_record_coverage",
        "mesh_id", "mesh_id_canonical", "mesh_label_canonical", "final_doid", "final_name",
        "concept_id", "concept_type", "concept_name", "mapping_relation", "match_method",
        "match_subtype", "in_top100", "review_status", "suggested_doid", "suggested_name", "fuzzy_score",
        "review_stratum", "review_decision", "review_doid", "review_notes", "reviewer_id", "review_date",
    ]
    for df in [plan, sample, priority]:
        for col in ["review_decision", "review_doid", "review_notes", "reviewer_id", "review_date"]:
            df[col] = ""
    plan = plan[[c for c in columns if c in plan.columns]].sort_values(["review_stratum", "n_records_total"], ascending=[True, False])
    sample = sample[[c for c in columns if c in sample.columns]]
    priority = priority[[c for c in columns if c in priority.columns]]

    plan.to_csv(ROOT / "data/curation/review_plan.csv", index=False)
    sample.to_csv(ROOT / "data/curation/review_sample_200.csv", index=False)
    priority.to_csv(ROOT / "data/curation/review_priority_95.csv", index=False)
    for name in ["curator1_review.csv", "curator2_review.csv"]:
        plan[["raw_disease_name", "review_decision", "review_doid", "review_notes"]].to_csv(
            ROOT / "data/curation" / name, index=False
        )
    print("plan", len(plan), "sample", len(sample), "priority95", len(priority))
    print("top100 coverage", float(plan[plan.review_stratum == "top100"].n_records_total.sum() / m.n_records_total.sum()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
