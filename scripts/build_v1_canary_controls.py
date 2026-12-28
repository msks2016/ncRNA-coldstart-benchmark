#!/usr/bin/env python3
"""Build v1 canary controls on the common random-split test pairs."""

from __future__ import annotations

import json
import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/v1.0/canary"
SEED = 20261109


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    assoc = pd.read_csv(ROOT / "data/processed/v1.0/associations_mesh_main_v1.csv", dtype=str, keep_default_na=False)
    entities = pd.read_csv(ROOT / "data/processed/v1.0/entities_mesh_main_v1.csv", dtype=str, keep_default_na=False)
    cancer = entities[entities["entity_type"] == "disease"].set_index("entity_id")["is_cancer"].to_dict()
    split = pd.read_csv(ROOT / "splits/v1.0/random/assignments.csv", dtype=str, keep_default_na=False)
    split = split[(split["repeat"] == "0") & (split["fold"] == "0")]
    test = split[split["partition"] == "test"][["disease_id", "ncrna_type", "ncrna_id"]].drop_duplicates()
    test_diseases = set(test["disease_id"])
    train = split[split["partition"] == "train"][["disease_id", "ncrna_type", "ncrna_id"]].drop_duplicates()
    full = assoc[["disease_id", "ncrna_type", "ncrna_id"]].drop_duplicates()
    cold = full[~full["disease_id"].isin(test_diseases)].copy()
    rng = random.Random(SEED)

    def sample(frame: pd.DataFrame, n: int) -> pd.DataFrame:
        if n >= len(frame):
            return frame.copy()
        indices = list(frame.index)
        rng.shuffle(indices)
        return frame.loc[indices[:n]].copy()

    size = sample(train, len(cold))

    cold = cold.copy()
    cold["is_cancer"] = cold["disease_id"].map(cancer).fillna("false").eq("true")
    n_cancer = int(cold["is_cancer"].sum())
    n_non = len(cold) - n_cancer
    train_c = train.copy()
    train_c["is_cancer"] = train_c["disease_id"].map(cancer).fillna("false").eq("true")
    cancer_pool = train_c[train_c["is_cancer"]]
    non_pool = train_c[~train_c["is_cancer"]]
    class_matched = pd.concat([
        sample(cancer_pool, min(n_cancer, len(cancer_pool))),
        sample(non_pool, min(n_non, len(non_pool))),
    ])
    if len(class_matched) < len(cold):
        class_matched = pd.concat([class_matched, sample(train.drop(class_matched.index, errors="ignore"), len(cold) - len(class_matched))])

    controls = {
        "warm_full": train,
        "warm_size_matched": size,
        "warm_size_class_matched": class_matched[["disease_id", "ncrna_type", "ncrna_id"]],
        "disease_cold": cold[["disease_id", "ncrna_type", "ncrna_id"]],
    }
    test.to_csv(OUT / "test_pairs.csv", index=False)
    for name, frame in controls.items():
        frame.drop_duplicates().to_csv(OUT / f"{name}_train.csv", index=False)
    summary = {
        "test_pairs": int(len(test)),
        "test_diseases": int(test["disease_id"].nunique()),
        "controls": {name: {"train_pairs": int(len(frame.drop_duplicates())), "train_diseases": int(frame["disease_id"].nunique())} for name, frame in controls.items()},
        "cold_cancer_fraction": float(n_cancer / len(cold)) if len(cold) else 0.0,
        "seed": SEED,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
