#!/usr/bin/env python3
"""Evaluate the same test pairs under warm and disease-cold training.

The random split's test set is not the same as the disease-heldout test set.
This control fixes one common test set C and compares:
  * warm: train on all non-C pairs;
  * disease-cold: remove every disease in C from training.
No ontology closure here; the point is the training-exclusion contrast.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    assoc = pd.read_csv(ROOT / "data/processed/associations_mesh_main_v1.csv", dtype=str, keep_default_na=False)
    random_assign = pd.read_csv(ROOT / "splits/main_mesh/random/assignments.csv", dtype=str, keep_default_na=False)
    test = random_assign[random_assign["partition"] == "test"].copy()
    key = ["ncrna_type", "ncrna_id", "disease_id"]
    test_keys = set(map(tuple, test[key].values.tolist()))
    test_diseases = set(test["disease_id"])
    assoc_keys = list(map(tuple, assoc[key].values.tolist()))
    assoc["_key"] = assoc_keys
    assoc["_is_test"] = [k in test_keys for k in assoc_keys]
    assoc["_is_cold"] = assoc["disease_id"].isin(test_diseases)
    rng = 20261107

    def write(name: str, pool: pd.DataFrame, disease_group_val: bool = False) -> None:
        pool = pool.sample(frac=1.0, random_state=rng).copy()
        if disease_group_val:
            diseases = sorted(pool["disease_id"].unique())
            n_val_dis = max(1, int(round(0.15 * len(diseases))))
            val_diseases = set(pd.Series(diseases).sample(n=n_val_dis, random_state=rng))
            pool["partition"] = "train"
            pool.loc[pool["disease_id"].isin(val_diseases), "partition"] = "val"
        else:
            n_val = max(1, int(round(0.15 * len(pool))))
            pool["partition"] = "train"
            pool.loc[pool.index[:n_val], "partition"] = "val"
        test_frame = assoc[assoc["_is_test"]].copy()
        test_frame["partition"] = "test"
        out = pd.concat([pool.drop(columns=["_key", "_is_test", "_is_cold"], errors="ignore"), test_frame.drop(columns=["_key", "_is_test", "_is_cold"], errors="ignore")])
        out["split_id"] = name
        out["repeat"] = 0
        out["fold"] = 0
        outdir = ROOT / "splits/controls" / name
        outdir.mkdir(parents=True, exist_ok=True)
        out.to_csv(outdir / "assignments.csv", index=False)
        (outdir / "manifest.json").write_text(json.dumps({
            "strategy": name, "test_pairs": len(test_frame), "train_pairs": int((out.partition == "train").sum()),
            "val_pairs": int((out.partition == "val").sum()), "test_diseases": len(test_diseases),
            "seed": rng,
        }, indent=2) + "\n", encoding="utf-8")
        print(name, len(out), "rows", "test", len(test_frame), "train", int((out.partition == "train").sum()), "val", int((out.partition == "val").sum()))

    write("common_test_warm", assoc[~assoc["_is_test"]])
    write("common_test_disease_cold", assoc[~assoc["_is_test"] & ~assoc["_is_cold"]], disease_group_val=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
