#!/usr/bin/env python3
"""Compute reviewer A vs B agreement and Cohen's kappa."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd
from sklearn.metrics import cohen_kappa_score

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "data/processed/kappa_v1_inputs/reviewer_A"
B = ROOT / "data/processed/kappa_v1_inputs/reviewer_B"

PAIRS = [
    ("precision_99", "precision_99.csv", "precision_99_B.csv"),
    ("mapped_757_sample", "mapped_757.csv", "mapped_757_sample10_B.csv"),
    ("unmapped_208_sample", "unmapped_208.csv", "unmapped_208_sample10_B.csv"),
    ("tail_919_sample", "tail_919.csv", "tail_919_sample10_B.csv"),
    ("auto_839_sample", "auto_839.csv", "auto_839_sample10_B.csv"),
]


def _nan_to_none(value):
    if isinstance(value, dict):
        return {k: _nan_to_none(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_nan_to_none(v) for v in value]
    if isinstance(value, float) and math.isnan(value):
        return None
    return value


def clean_name(value: str) -> str:
    return str(value).replace("¬†", " ").replace("\xa0", " ").strip()


def norm_decision(value: str) -> str:
    value = str(value).strip().lower()
    if value in {"mapped", "confirm", "correct"}:
        return "mapped"
    if value in {"unmapped", "reject"}:
        return "unmapped"
    if value == "ambiguous":
        return "ambiguous"
    return value


def main() -> int:
    out = {}
    for name, a_file, b_file in PAIRS:
        a = pd.read_csv(A / a_file, dtype=str, keep_default_na=False)
        b = pd.read_csv(B / b_file, dtype=str, keep_default_na=False)
        a["clean"] = a["raw_disease_name"].map(clean_name)
        b["clean"] = b["raw_disease_name"].map(clean_name)
        x = b.merge(a[["clean", "human_decision", "human_doid"]], on="clean", suffixes=("_b", "_a"))
        if not len(x):
            continue
        a_dec = x["human_decision_a"].map(norm_decision)
        b_dec = x["human_decision_b"].map(norm_decision)
        both = (a_dec == "mapped") & (b_dec == "mapped")
        exact = both & (x["human_doid_a"].str.upper().str.strip() == x["human_doid_b"].str.upper().str.strip())
        a_bin = a_dec.eq("mapped")
        b_bin = b_dec.eq("mapped")
        out[name] = {
            "n": int(len(x)),
            "agreement_category": float((a_dec == b_dec).mean()),
            "kappa_category": float(cohen_kappa_score(a_dec, b_dec)),
            "binary_mapped_agreement": float((a_bin == b_bin).mean()),
            "kappa_binary_mapped": float(cohen_kappa_score(a_bin, b_bin)),
            "both_mapped": int(both.sum()),
            "exact_doid_agreement": float(exact.sum() / max(int(both.sum()), 1)),
        }
    # cancer
    a = pd.read_csv(A / "cancer_55.csv", dtype=str, keep_default_na=False)
    b = pd.read_csv(B / "cancer_55_B.csv", dtype=str, keep_default_na=False)
    x = b.merge(a[["raw_disease_name", "human_cancer_label"]], on="raw_disease_name", suffixes=("_b", "_a"))
    a_bin = x["human_cancer_label_a"].eq("cancer")
    b_bin = x["human_cancer_label_b"].eq("cancer")
    out["cancer_55"] = {
        "n": int(len(x)),
        "agreement": float((x["human_cancer_label_b"] == x["human_cancer_label_a"]).mean()),
        "kappa": float(cohen_kappa_score(x["human_cancer_label_a"], x["human_cancer_label_b"])) if x["human_cancer_label_a"].nunique() > 1 else None,
        "binary_cancer_agreement": float((a_bin == b_bin).mean()),
        "kappa_binary_cancer": float(cohen_kappa_score(a_bin, b_bin)),
    }
    # blockers
    a = pd.read_csv(A / "blockers_16.csv", dtype=str, keep_default_na=False)
    b = pd.read_csv(B / "blockers_16_B.csv", dtype=str, keep_default_na=False)
    x = b.merge(a[["raw_disease_name", "human_decision"]], on="raw_disease_name", suffixes=("_b", "_a"))
    a_dec = x["human_decision_a"].map(norm_decision)
    b_dec = x["human_decision_b"].map(norm_decision)
    out["blockers_16"] = {
        "n": int(len(x)),
        "agreement": float((a_dec == b_dec).mean()),
        "kappa": float(cohen_kappa_score(a_dec, b_dec)),
        "binary_mapped_agreement": float((a_dec.eq("mapped") == b_dec.eq("mapped")).mean()),
        "kappa_binary_mapped": float(cohen_kappa_score(a_dec.eq("mapped"), b_dec.eq("mapped"))),
    }
    payload = {
        "status": "post_adjudication_consensus",
        "not_reliability": True,
        "note": ("Post-adjudication agreement after reconciliation forced consensus. "
                 "Not an independent inter-rater reliability estimate. Use "
                 "second_reviewer_kappa_v0.json (pre-adjudication) for reliability."),
        "generated": "2026-11-12",
        "results": out,
    }
    (ROOT / "data/processed/second_reviewer_kappa_v1.json").write_text(
        json.dumps(_nan_to_none(payload), indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
