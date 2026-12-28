#!/usr/bin/env python3
"""Mapping precision with stratification and a record-weighted error rate.

Default scope: auto-accepted exact matches outside the top 100 by record count.
This is the population for which the zero-error upper bound is meaningful.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import pandas as pd


def wilson(k: int, n: int, z: float = 1.96) -> list[float]:
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return [max(0.0, centre - half), min(1.0, centre + half)]


def zero_error_upper(n: int, alpha: float = 0.05) -> float | None:
    if n == 0:
        return None
    return 1.0 - alpha ** (1.0 / n)


def summarize(df: pd.DataFrame) -> dict:
    reviewed = df[df["review_decision"].str.strip().ne("")].copy()
    mapped = reviewed[reviewed["review_decision"].str.lower().eq("mapped")].copy()
    # Precision denominator is every reviewed string. Ambiguous is an error
    # for this audit, matching the review report's 97/99 result.
    correct = (
        reviewed["review_doid"].str.upper().str.strip()
        == reviewed["final_doid"].str.upper().str.strip()
    ) & reviewed["review_decision"].str.lower().eq("mapped")
    k, n = int(correct.sum()), int(len(reviewed))
    weights = pd.to_numeric(reviewed.get("n_records_total", 0), errors="coerce").fillna(0)
    wrong = ~correct
    mapped_correct = (
        mapped["review_doid"].str.upper().str.strip()
        == mapped["final_doid"].str.upper().str.strip()
    )
    mapped_weights = pd.to_numeric(mapped.get("n_records_total", 0), errors="coerce").fillna(0)
    out = {
        "n_candidates": int(len(df)),
        "n_reviewed": n,
        "n_mapped_reviewed": int(len(mapped)),
        "n_correct": k,
        "precision": (k / n) if n else None,
        "precision_95ci": wilson(k, n) if n else None,
        "candidate_zero_error_95_upper": zero_error_upper(len(df)),
        "zero_error_95_upper": zero_error_upper(n),
        "error_rate_among_mapped": float((~mapped_correct).sum() / len(mapped)) if len(mapped) else None,
        "record_weighted_error_among_mapped": float(mapped_weights[~mapped_correct].sum() / mapped_weights.sum()) if len(mapped) and mapped_weights.sum() else None,
        "record_weighted_error_among_reviewed": float(weights[wrong].sum() / weights.sum()) if n and weights.sum() else None,
    }
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reviewed", required=True)
    parser.add_argument("--out", default="data/curation/mapping_precision.json")
    parser.add_argument("--all", action="store_true", help="use all rows, not only auto-exact outside top100")
    args = parser.parse_args()
    df = pd.read_csv(args.reviewed, dtype=str).fillna("")
    df["n_records_total"] = pd.to_numeric(df.get("n_records_total", 0), errors="coerce").fillna(0).astype(int)
    if not args.all:
        df = df[
            df["match_method"].eq("exact")
            & df["review_status"].eq("auto")
            & df["in_top100"].str.lower().eq("false")
        ].copy()
    result = {"scope": "all" if args.all else "auto_exact_outside_top100", "overall": summarize(df), "strata": []}
    for (source, subtype), group in df.groupby(["primary_source", "match_subtype"]):
        result["strata"].append({"source": source, "match_subtype": subtype, **summarize(group)})
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
