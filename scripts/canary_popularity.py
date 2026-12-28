#!/usr/bin/env python3
"""Historical popularity canary with sampled test negatives.

SUPERSEDED by D018 (global ranking; unlabeled pairs training-only). Retained
only to reproduce the earlier diagnostic. Do not use its AUROC as the paper's
canary result.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.metrics import roc_auc


def sample_negatives(test: pd.DataFrame, positives: pd.DataFrame, train: pd.DataFrame, k: int = 5, seed: int = 20261107) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    all_ncrna = sorted(positives["ncrna_id"].unique())
    degree = train.groupby("ncrna_id").size().to_dict()
    by_degree = {}
    for ncrna in all_ncrna:
        by_degree.setdefault(degree.get(ncrna, 0), []).append(ncrna)
    rows = []
    for disease, group in test.groupby("disease_id"):
        known = set(positives.loc[positives.disease_id == disease, "ncrna_id"])
        for pos in list(group["ncrna_id"]):
            target = degree.get(pos, 0)
            ordered_degrees = sorted(by_degree, key=lambda value: abs(value - target))
            candidates = []
            for value in ordered_degrees:
                candidates.extend(n for n in by_degree[value] if n not in known)
                if len(candidates) >= k:
                    break
            if not candidates:
                continue
            chosen = rng.choice(candidates, size=min(k, len(candidates)), replace=False)
            for negative in chosen:
                rows.append({"disease_id": disease, "ncrna_id": str(negative), "label": 0})
    return pd.DataFrame(rows)


def evaluate(assignments_path: Path, positives: pd.DataFrame, label: str) -> dict:
    assign = pd.read_csv(assignments_path, dtype=str, keep_default_na=False)
    train = assign[assign.partition == "train"]
    test = assign[assign.partition == "test"][["disease_id", "ncrna_id"]].copy()
    test["label"] = 1
    negatives = sample_negatives(test, positives, train)
    test_all = pd.concat([test, negatives[["disease_id", "ncrna_id", "label"]]], ignore_index=True)
    disease_degree = train.groupby("disease_id").size().to_dict()
    ncrna_degree = train.groupby("ncrna_id").size().to_dict()
    test_all["score_disease"] = test_all["disease_id"].map(lambda d: math.log1p(disease_degree.get(d, 0)))
    test_all["score_combined"] = test_all.apply(
        lambda row: math.log1p(disease_degree.get(row.disease_id, 0)) + math.log1p(ncrna_degree.get(row.ncrna_id, 0)),
        axis=1,
    )

    def macro_auc(column: str):
        vals = []
        for _, group in test_all.groupby("disease_id"):
            value = roc_auc(group.label.tolist(), group[column].tolist())
            if value is not None:
                vals.append(value)
        return float(np.mean(vals)) if vals else None

    observed = macro_auc("score_combined")
    disease_only = macro_auc("score_disease")
    rng = np.random.default_rng(20261107)
    permuted = []
    for _ in range(200):
        vals = []
        for disease, group in test_all.groupby("disease_id"):
            labels = group.label.to_numpy().copy()
            rng.shuffle(labels)
            value = roc_auc(labels.tolist(), group["score_combined"].tolist())
            if value is not None:
                vals.append(value)
        if vals:
            permuted.append(float(np.mean(vals)))
    return {
        "split": label,
        "test_pairs": int(len(test)),
        "negatives": int(len(negatives)),
        "macro_auroc_combined_popularity": observed,
        "macro_auroc_disease_popularity_only": disease_only,
        "positive_mean_training_degree": float(np.mean([ncrna_degree.get(x, 0) for x in test.ncrna_id])),
        "negative_mean_training_degree": float(np.mean([ncrna_degree.get(x, 0) for x in negatives.ncrna_id])) if len(negatives) else None,
        "permuted_macro_auroc_mean": float(np.mean(permuted)) if permuted else None,
        "permuted_macro_auroc_95": [float(np.percentile(permuted, 2.5)), float(np.percentile(permuted, 97.5))] if permuted else None,
    }


def main() -> int:
    positives = pd.read_csv(ROOT / "data/processed/associations_mesh_main_v1.csv", dtype=str, keep_default_na=False)
    results = []
    for name in ["common_test_warm_size_class_matched", "common_test_disease_cold"]:
        path = ROOT / "splits/controls" / name / "assignments.csv"
        results.append(evaluate(path, positives, name))
    out = ROOT / "data/processed/canary_popularity.json"
    out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
