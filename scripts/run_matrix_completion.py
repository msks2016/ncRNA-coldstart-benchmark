#!/usr/bin/env python3
"""Warm-start matrix completion pilot on a v1.1 split."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.decomposition import TruncatedSVD

ROOT = Path(__file__).resolve().parents[1]


def rank_of(target: float, base: np.ndarray) -> float:
    greater = int((base > target).sum())
    equal = int((base == target).sum())
    return greater + 1.0 + equal / 2.0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", default="splits/v1.1/random/assignments.csv")
    parser.add_argument("--assoc", default="data/processed/v1.1/associations_mesh_main_v1.csv")
    parser.add_argument("--repeat", default="0")
    parser.add_argument("--fold", default="0")
    parser.add_argument("--rank", type=int, default=32)
    parser.add_argument("--out", default="data/processed/v1.1/matrix_completion_random.json")
    args = parser.parse_args()

    assoc = pd.read_csv(ROOT / args.assoc, dtype=str, keep_default_na=False)
    assoc = assoc[["ncrna_id", "ncrna_type", "disease_id"]].drop_duplicates()
    universe = {t: sorted(g["ncrna_id"].unique()) for t, g in assoc.groupby("ncrna_type")}
    split = pd.read_csv(ROOT / args.split, dtype=str, keep_default_na=False)
    split = split[(split["repeat"] == args.repeat) & (split["fold"] == args.fold)]
    train = split[split["partition"] == "train"][["disease_id", "ncrna_id", "ncrna_type"]].drop_duplicates()
    test = split[split["partition"] == "test"][["disease_id", "ncrna_id", "ncrna_type"]].drop_duplicates()

    diseases = sorted(train["disease_id"].unique())
    ncrnas = sorted(train["ncrna_id"].unique())
    d_index = {d: i for i, d in enumerate(diseases)}
    n_index = {n: i for i, n in enumerate(ncrnas)}
    rows = [n_index[n] for n in train["ncrna_id"]]
    cols = [d_index[d] for d in train["disease_id"]]
    matrix = csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(ncrnas), len(diseases)))
    svd = TruncatedSVD(n_components=min(args.rank, min(matrix.shape) - 1), random_state=20261112)
    u = svd.fit_transform(matrix)
    v = svd.components_

    by_disease = {}
    unsupported = 0
    for row in test.itertuples():
        # Warm-start matrix completion cannot score a cold disease or a cold ncRNA.
        if row.disease_id not in d_index or row.ncrna_id not in n_index:
            unsupported += 1
        else:
            by_disease.setdefault(row.disease_id, []).append(row)

    results = {"mrr": [], "h10": [], "h50": [], "pct": []}
    per_disease = {}
    for disease, rows in by_disease.items():
        d = d_index[disease]
        scores = u @ v[:, d]
        known = set(assoc.loc[assoc.disease_id == disease, "ncrna_id"])
        vals = {"mrr": [], "h10": [], "h50": [], "pct": []}
        for ncrna_type, group in pd.DataFrame(rows).groupby("ncrna_type"):
            candidates = [n for n in universe[ncrna_type] if n not in known]
            base = np.asarray([scores[n_index[n]] if n in n_index else 0.0 for n in candidates])
            for r in group.itertuples():
                target = scores[n_index[r.ncrna_id]] if r.ncrna_id in n_index else 0.0
                rank = rank_of(target, base)
                n = len(base) + 1
                vals["mrr"].append(1.0 / rank)
                vals["h10"].append(1.0 if rank <= 10 else 0.0)
                vals["h50"].append(1.0 if rank <= 50 else 0.0)
                vals["pct"].append(1.0 - (rank - 1) / (n - 1) if n > 1 else 1.0)
        per_disease[disease] = vals
        for k in results:
            results[k].extend(vals[k])

    summary = {
        "split": args.split,
        "repeat": args.repeat,
        "fold": args.fold,
        "rank": args.rank,
        "train_pairs": int(len(train)),
        "test_pairs": int(len(test)),
        "test_diseases": int(test["disease_id"].nunique()),
        "supported_test_pairs": int(len(test) - unsupported),
        "unsupported_test_pairs": int(unsupported),
        "coverage": float(1 - unsupported / max(len(test), 1)),
        "macro_mrr": float(np.mean([np.mean(v["mrr"]) for v in per_disease.values()])) if per_disease else None,
        "macro_hits10": float(np.mean([np.mean(v["h10"]) for v in per_disease.values()])) if per_disease else None,
        "macro_hits50": float(np.mean([np.mean(v["h50"]) for v in per_disease.values()])) if per_disease else None,
        "macro_percentile": float(np.mean([np.mean(v["pct"]) for v in per_disease.values()])) if per_disease else None,
        "note": "Matrix completion can only score diseases present in the training matrix. Cold diseases are unsupported, not assigned chance.",
    }
    (ROOT / args.out).write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
