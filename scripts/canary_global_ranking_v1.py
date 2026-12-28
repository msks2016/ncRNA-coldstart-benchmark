#!/usr/bin/env python3
"""Global-ranking popularity canary for v1.0-provisional.

No sampled test negatives.  Candidates are same-type ncRNAs; training positives
for the test disease are removed; filtered ranking removes the other known
positives. Ties use average ranks.  Metrics are Hits@k, MRR, percentile rank.
"""

from __future__ import annotations

import bisect
import json
import math
import random
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/processed/v1.0/canary"
ASSOC = ROOT / "data/processed/v1.0/associations_mesh_main_v1.csv"
SEED = 20261109
N_PERM = 200


def macro(values: dict[str, list[float]]) -> float | None:
    per_disease = [float(np.mean(v)) for v in values.values() if v]
    return float(np.mean(per_disease)) if per_disease else None


def main() -> int:
    rng = random.Random(SEED)
    assoc = pd.read_csv(ASSOC, dtype=str, keep_default_na=False)
    test = pd.read_csv(BASE / "test_pairs.csv", dtype=str, keep_default_na=False)
    controls = {
        name: pd.read_csv(BASE / f"{name}_train.csv", dtype=str, keep_default_na=False)
        for name in ["warm_full", "warm_size_matched", "warm_size_class_matched", "disease_cold"]
    }
    universe = {t: sorted(g["ncrna_id"].unique()) for t, g in assoc.groupby("ncrna_type")}
    known = {
        (d, t): set(g["ncrna_id"])
        for (d, t), g in assoc.groupby(["disease_id", "ncrna_type"])
    }
    result = {}
    for name, train in controls.items():
        degree = train.groupby("ncrna_id").size().to_dict()
        cache = {}
        actual = defaultdict(lambda: {"rank": [], "mrr": [], "h10": [], "h50": [], "pct": [], "n": []})
        for row in test.itertuples():
            key = (row.disease_id, row.ncrna_type)
            if key not in cache:
                base = [n for n in universe[row.ncrna_type] if n not in known.get(key, set())]
                scores = np.array([degree.get(n, 0) for n in base], dtype=float)
                order = np.argsort(scores)
                sorted_scores = scores[order]
                cache[key] = (base, scores, sorted_scores)
            base, scores, sorted_scores = cache[key]
            target_score = float(degree.get(row.ncrna_id, 0))
            greater = len(scores) - bisect.bisect_right(sorted_scores, target_score)
            equal = bisect.bisect_right(sorted_scores, target_score) - bisect.bisect_left(sorted_scores, target_score)
            rank = greater + (equal + 1) / 2.0
            n_candidates = len(scores) + 1
            actual[row.disease_id]["rank"].append(rank)
            actual[row.disease_id]["mrr"].append(1.0 / rank)
            actual[row.disease_id]["h10"].append(1.0 if rank <= 10 else 0.0)
            actual[row.disease_id]["h50"].append(1.0 if rank <= 50 else 0.0)
            actual[row.disease_id]["pct"].append(1.0 - (rank - 1) / (n_candidates - 1) if n_candidates > 1 else 1.0)
            actual[row.disease_id]["n"].append(n_candidates)

        # analytic chance for the per-positive MRR
        chance_mrr = float(np.mean([ (math.log(n) + 0.5772156649) / n for n in [x for v in actual.values() for x in v["n"]] ]))
        observed = {
            "macro_mrr": macro({d: v["mrr"] for d, v in actual.items()}),
            "macro_hits10": macro({d: v["h10"] for d, v in actual.items()}),
            "macro_hits50": macro({d: v["h50"] for d, v in actual.items()}),
            "macro_percentile": macro({d: v["pct"] for d, v in actual.items()}),
            "mean_candidate_size": float(np.mean([x for v in actual.values() for x in v["n"]])),
            "analytic_chance_mrr": chance_mrr,
            "n_test_pairs": int(len(test)),
            "n_test_diseases": int(test["disease_id"].nunique()),
        }

        # label permutation: choose a random non-known candidate per test pair
        perm_mrr, perm_h10, perm_pct = [], [], []
        for _ in range(N_PERM):
            by_disease = defaultdict(list)
            for row in test.itertuples():
                base, scores, sorted_scores = cache[(row.disease_id, row.ncrna_type)]
                if not base:
                    continue
                idx = rng.randrange(len(base))
                chosen = float(scores[idx])
                greater = len(scores) - bisect.bisect_right(sorted_scores, chosen)
                equal = bisect.bisect_right(sorted_scores, chosen) - bisect.bisect_left(sorted_scores, chosen)
                rank = greater + (equal + 1) / 2.0
                by_disease[row.disease_id].append((rank, len(scores)))
            perm_mrr.append(macro({d: [1.0 / r for r, _ in v] for d, v in by_disease.items()}))
            perm_h10.append(macro({d: [1.0 if r <= 10 else 0.0 for r, _ in v] for d, v in by_disease.items()}))
            perm_pct.append(macro({d: [1.0 - (r - 1) / (n - 1) if n > 1 else 1.0 for r, n in v] for d, v in by_disease.items()}))
        result[name] = {
            "observed": observed,
            "permutation": {
                "n": N_PERM,
                "mrr_mean": float(np.mean(perm_mrr)),
                "mrr_95": [float(np.percentile(perm_mrr, 2.5)), float(np.percentile(perm_mrr, 97.5))],
                "hits10_mean": float(np.mean(perm_h10)),
                "hits10_95": [float(np.percentile(perm_h10, 2.5)), float(np.percentile(perm_h10, 97.5))],
                "percentile_mean": float(np.mean(perm_pct)),
            },
        }
        print(name, json.dumps(result[name]["observed"], indent=2))
    out = ROOT / "data/processed/v1.0/canary/global_ranking_popularity.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
