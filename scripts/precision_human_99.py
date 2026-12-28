#!/usr/bin/env python3
"""Compute human precision on the 99 auto-exact stratum."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {"correct", "incorrect", "ambiguous", "mapped", "unmapped"}


def wilson(k: int, n: int, z: float = 1.96) -> list[float]:
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return [max(0.0, centre - half), min(1.0, centre + half)]


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--sheet", default="data/curation/blind/precision_99.csv")
    parser.add_argument("--reference", default="data/curation/precision_99_human_review.csv")
    args = parser.parse_args()
    df = pd.read_csv(ROOT / args.sheet, dtype=str, keep_default_na=False)
    ref = pd.read_csv(ROOT / args.reference, dtype=str, keep_default_na=False)
    df = df.merge(ref[["raw_disease_name", "v1_final_doid"]], on="raw_disease_name", how="left")
    missing = []
    for row in df.itertuples():
        decision = str(row.human_decision).strip().lower()
        if decision not in ALLOWED:
            missing.append(row.raw_disease_name)
        if not str(row.reviewer_id).strip() or not str(row.reviewed_at).strip():
            missing.append(row.raw_disease_name)
    if missing:
        print(f"INCOMPLETE: {len(set(missing))} rows need human_decision/reviewer/date")
        return 1
    positive = df["human_decision"].str.lower().isin(["mapped", "correct", "confirm"])
    correct = positive & (df["human_doid"].str.upper().str.strip() == df["v1_final_doid"].str.upper().str.strip())
    k, n = int(correct.sum()), int(len(df))
    weights = pd.to_numeric(df["n_records_total"], errors="coerce").fillna(0)
    payload = {
        "label": "human precision (single reviewer)",
        "status": "single_reviewer_complete_pending_second_reviewer",
        "definition": "human DOID equals the v1 auto-exact DOID",
        "n": n,
        "correct": k,
        "incorrect": int((~correct).sum()),
        "ambiguous": int(df["human_decision"].str.lower().eq("ambiguous").sum()),
        "precision": k / n if n else None,
        "precision_95ci": wilson(k, n) if n else None,
        "record_weighted_error": float(weights[~correct].sum() / weights.sum()) if weights.sum() else None,
    }
    (ROOT / "data/processed/precision_99_human.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
