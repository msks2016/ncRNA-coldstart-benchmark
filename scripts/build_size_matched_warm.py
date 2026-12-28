#!/usr/bin/env python3
"""Size-match the warm common-test control to the disease-cold control.

Warm has far more training pairs than cold. This script keeps the same 4,176
test pairs, samples 1,485 warm training pairs and 226 validation pairs, and
writes a diagnosis of which diseases dominate the cold training set.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    warm = pd.read_csv(ROOT / "splits/controls/common_test_warm/assignments.csv", dtype=str, keep_default_na=False)
    cold = pd.read_csv(ROOT / "splits/controls/common_test_disease_cold/assignments.csv", dtype=str, keep_default_na=False)
    warm_train = warm[warm.partition == "train"].sample(frac=1.0, random_state=20261107)
    warm_val = warm[warm.partition == "val"].sample(frac=1.0, random_state=20261107)
    n_train = int((cold.partition == "train").sum())
    n_val = int((cold.partition == "val").sum())
    test = warm[warm.partition == "test"].copy()
    train = warm_train.head(n_train).copy()
    val = warm_val.head(n_val).copy()
    out = pd.concat([train, val, test], ignore_index=True)
    out["split_id"] = "common_test_warm_size_matched"
    outdir = ROOT / "splits/controls/common_test_warm_size_matched"
    outdir.mkdir(parents=True, exist_ok=True)
    out.to_csv(outdir / "assignments.csv", index=False)
    (outdir / "manifest.json").write_text(json.dumps({
        "strategy": "common_test_warm_size_matched",
        "test_pairs": int((out.partition == "test").sum()),
        "train_pairs": int((out.partition == "train").sum()),
        "val_pairs": int((out.partition == "val").sum()),
        "note": "warm training subsampled to the cold training size; same test pairs",
    }, indent=2) + "\n", encoding="utf-8")

    # Which diseases drive the cold training set?
    entities = pd.read_csv(ROOT / "data/processed/entities_mesh_main_v1.csv", dtype=str, keep_default_na=False)
    dm = entities[entities.entity_type == "disease"].set_index("entity_id")
    summary = cold[cold.partition == "train"].groupby("disease_id").size().reset_index(name="train_pairs")
    summary["is_cancer"] = summary["disease_id"].map(dm["is_cancer"]).fillna("false")
    summary["is_neoplasm"] = summary["disease_id"].map(dm["is_neoplasm"]).fillna("false")
    summary = summary.sort_values("train_pairs", ascending=False)
    summary.to_csv(ROOT / "data/processed/cold_training_disease_summary.csv", index=False)

    # Class-matched warm control: sample warm training from non-cancer pairs only.
    warm_train = warm[warm.partition == "train"].copy()
    warm_train["is_cancer"] = warm_train["disease_id"].map(dm["is_cancer"]).fillna("false")
    noncancer = warm_train[warm_train["is_cancer"] == "false"].sample(frac=1.0, random_state=20261107)
    noncancer_out = pd.concat([
        noncancer.head(n_train),
        warm_val.head(n_val),
        test,
    ], ignore_index=True)
    noncancer_out["split_id"] = "common_test_warm_size_matched_noncancer"
    nc_dir = ROOT / "splits/controls/common_test_warm_size_matched_noncancer"
    nc_dir.mkdir(parents=True, exist_ok=True)
    noncancer_out.to_csv(nc_dir / "assignments.csv", index=False)
    (nc_dir / "manifest.json").write_text(json.dumps({
        "strategy": "common_test_warm_size_matched_noncancer",
        "test_pairs": int((noncancer_out.partition == "test").sum()),
        "train_pairs": int((noncancer_out.partition == "train").sum()),
        "val_pairs": int((noncancer_out.partition == "val").sum()),
        "note": "warm training size- and cancer-class-matched to cold; same test pairs",
    }, indent=2) + "\n", encoding="utf-8")

    # Size- and cancer-class-matched warm control: match the cold train cancer fraction.
    cold_train = cold[cold.partition == "train"].copy()
    cold_train["is_cancer"] = cold_train["disease_id"].map(dm["is_cancer"]).fillna("false")
    cold_cancer_frac = float((cold_train["is_cancer"] == "true").mean())
    n_cancer = int(round(cold_cancer_frac * n_train))
    n_non = n_train - n_cancer
    warm_train_c = warm_train[warm_train["is_cancer"] == "true"].sample(frac=1.0, random_state=20261107)
    warm_train_n = warm_train[warm_train["is_cancer"] == "false"].sample(frac=1.0, random_state=20261107)
    class_train = pd.concat([warm_train_c.head(n_cancer), warm_train_n.head(n_non)], ignore_index=True)
    class_val = warm_val.head(n_val)  # validation size matched; class balance is approximate
    class_out = pd.concat([class_train, class_val, test], ignore_index=True)
    class_out["split_id"] = "common_test_warm_size_class_matched"
    cc_dir = ROOT / "splits/controls/common_test_warm_size_class_matched"
    cc_dir.mkdir(parents=True, exist_ok=True)
    class_out.to_csv(cc_dir / "assignments.csv", index=False)
    (cc_dir / "manifest.json").write_text(json.dumps({
        "strategy": "common_test_warm_size_class_matched",
        "test_pairs": int((class_out.partition == "test").sum()),
        "train_pairs": int((class_out.partition == "train").sum()),
        "val_pairs": int((class_out.partition == "val").sum()),
        "cold_cancer_fraction": cold_cancer_frac,
        "note": "warm training size- and cancer-class-matched to cold; same test pairs",
    }, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({
        "warm_train_original": int((warm.partition == "train").sum()),
        "cold_train": n_train,
        "warm_train_matched": int((out.partition == "train").sum()),
        "warm_train_matched_noncancer": int((noncancer_out.partition == "train").sum()),
        "warm_train_matched_class": int((class_out.partition == "train").sum()),
        "test": int((out.partition == "test").sum()),
        "cold_train_diseases": int(len(summary)),
        "cold_cancer_fraction": cold_cancer_frac,
        "cold_top_disease_share": float(summary.train_pairs.head(5).sum() / max(n_train, 1)),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
