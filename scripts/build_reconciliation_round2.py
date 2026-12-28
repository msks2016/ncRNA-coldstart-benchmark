#!/usr/bin/env python3
"""Build A/B disagreement reconciliation sheet."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "data/curation/human_review_return/reviewer_A"
B = ROOT / "data/curation/second_reviewer"
OUT = ROOT / "data/curation/reconciliation_round2.csv"


def clean(value: str) -> str:
    return str(value).replace("¬†", " ").replace("\xa0", " ").strip()


def norm(value: str) -> str:
    value = str(value).strip().lower()
    if value in {"mapped", "confirm", "correct", "keep_mapping"}:
        return "mapped"
    if value in {"unmapped", "reject"}:
        return "unmapped"
    return value


def main() -> int:
    rows = []
    for task, a_file, b_file in [
        ("precision", "precision_99.csv", "precision_99_B.csv"),
        ("mapped_757", "mapped_757.csv", "mapped_757_sample10_B.csv"),
        ("unmapped_208", "unmapped_208.csv", "unmapped_208_sample10_B.csv"),
        ("tail_919", "tail_919.csv", "tail_919_sample10_B.csv"),
        ("auto_839", "auto_839.csv", "auto_839_sample10_B.csv"),
    ]:
        a = pd.read_csv(A / a_file, dtype=str, keep_default_na=False)
        b = pd.read_csv(B / b_file, dtype=str, keep_default_na=False)
        a["clean"] = a["raw_disease_name"].map(clean)
        b["clean"] = b["raw_disease_name"].map(clean)
        x = b.merge(a[["clean", "human_decision", "human_doid"]], on="clean", suffixes=("_B", "_A"))
        for row in x.itertuples():
            if norm(row.human_decision_A) != norm(row.human_decision_B):
                rows.append({
                    "task": task,
                    "raw_disease_name": row.clean,
                    "reviewer_A_decision": row.human_decision_A,
                    "reviewer_A_doid": row.human_doid_A,
                    "reviewer_B_decision": row.human_decision_B,
                    "reviewer_B_doid": row.human_doid_B,
                    "issue": "mapping category disagreement",
                    "final_decision": "",
                    "final_doid": "",
                    "final_cancer_label": "",
                    "adjudicator": "",
                    "reviewed_at": "",
                    "notes": "",
                })
    # cancer labels
    a = pd.read_csv(A / "cancer_55.csv", dtype=str, keep_default_na=False)
    b = pd.read_csv(B / "cancer_55_B.csv", dtype=str, keep_default_na=False)
    x = b.merge(a[["raw_disease_name", "human_cancer_label"]], on="raw_disease_name", suffixes=("_B", "_A"))
    for row in x.itertuples():
        if row.human_cancer_label_A != row.human_cancer_label_B:
            rows.append({
                "task": "cancer_55",
                "raw_disease_name": row.raw_disease_name,
                "reviewer_A_decision": row.human_cancer_label_A,
                "reviewer_A_doid": row.final_doid,
                "reviewer_B_decision": row.human_cancer_label_B,
                "reviewer_B_doid": row.final_doid,
                "issue": "cancer label disagreement",
                "final_decision": "",
                "final_doid": "",
                "final_cancer_label": "",
                "adjudicator": "",
                "reviewed_at": "",
                "notes": "",
            })
    # blockers
    a = pd.read_csv(A / "blockers_16.csv", dtype=str, keep_default_na=False)
    b = pd.read_csv(B / "blockers_16_B.csv", dtype=str, keep_default_na=False)
    x = b.merge(a[["raw_disease_name", "human_decision", "human_doid"]], on="raw_disease_name", suffixes=("_B", "_A"))
    for row in x.itertuples():
        if norm(row.human_decision_A) != norm(row.human_decision_B):
            rows.append({
                "task": "blockers_16",
                "raw_disease_name": row.raw_disease_name,
                "reviewer_A_decision": row.human_decision_A,
                "reviewer_A_doid": row.human_doid_A,
                "reviewer_B_decision": row.human_decision_B,
                "reviewer_B_doid": row.human_doid_B,
                "issue": "blocker decision disagreement",
                "final_decision": "",
                "final_doid": "",
                "final_cancer_label": "",
                "adjudicator": "",
                "reviewed_at": "",
                "notes": "",
            })
    df = pd.DataFrame(rows).sort_values(["task", "raw_disease_name"])
    df.to_csv(OUT, index=False)
    summary = {"rows": int(len(df)), "by_task": df["task"].value_counts().to_dict(), "file": str(OUT.relative_to(ROOT))}
    (ROOT / "data/processed/reconciliation_round2_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
