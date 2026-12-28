#!/usr/bin/env python3
"""Content-only baseline pilot on a v1.1 split.

The model is trained on training positives plus sampled training-visible
negatives. Test diseases are ranked against same-type ncRNAs; other known
positives of the test disease are filtered out. No test negatives are used.

Features are available for a cold disease:
- candidate ncRNA training degree (excluding the target disease);
- max/mean ontology similarity between the target disease and the candidate's
  training-associated diseases;
- max/mean disease-name token similarity;
- candidate disease count.

The target disease is represented only by its MeSH tree and name. No disease
degree or test label is used.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
STOP = {"of", "the", "and", "with", "disease", "diseases", "syndrome", "disorder", "disorders", "neoplasm", "neoplasms"}


def tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", str(text).lower()) if len(t) > 2 and t not in STOP}


def tree_ancestors(tree_field: str) -> set[str]:
    out = set()
    for tree in str(tree_field).split(";"):
        tree = tree.strip()
        if not tree:
            continue
        parts = tree.split(".")
        for i in range(1, len(parts) + 1):
            out.add(".".join(parts[:i]))
    return out


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", default="splits/v1.1/disease_heldout/assignments.csv")
    parser.add_argument("--assoc", default="data/processed/v1.1/associations_mesh_main_v1.csv")
    parser.add_argument("--repeat", default="0")
    parser.add_argument("--fold", default="0")
    parser.add_argument("--neg-per-pos", type=int, default=3)
    parser.add_argument("--out", default="data/processed/v1.1/content_pilot.json")
    parser.add_argument("--seed", type=int, default=20261112)
    parser.add_argument("--model", choices=["logistic", "gbdt"], default="gbdt")
    parser.add_argument("--ncrna-type", default="")
    parser.add_argument("--c", type=float, default=1.0)
    args = parser.parse_args()
    rng = random.Random(args.seed)

    assoc = pd.read_csv(ROOT / args.assoc, dtype=str, keep_default_na=False)
    assoc = assoc[["ncrna_id", "ncrna_type", "disease_id", "disease_name", "mesh_tree"]].drop_duplicates()
    entities = pd.read_csv(ROOT / "data/processed/v1.1/entities_mesh_main_v1.csv", dtype=str, keep_default_na=False)
    seq_features = {}
    seq_path = ROOT / "data/interim/ncrna_sequence_features_v2.csv"
    if seq_path.exists():
        seq_df = pd.read_csv(seq_path, dtype=str, keep_default_na=False)
        for row in seq_df.itertuples():
            seq_features[row.ncrna_id] = [float(x) for x in row[2:]]
    family_of = {
        row.entity_id: row.family_id
        for row in entities[entities["entity_type"] == "ncrna"].itertuples()
        if str(row.family_id).strip()
    }
    disease_meta = assoc.drop_duplicates("disease_id").set_index("disease_id")
    disease_anc = {d: tree_ancestors(row.mesh_tree) for d, row in disease_meta.iterrows()}
    disease_tok = {d: tokens(row.disease_name) for d, row in disease_meta.iterrows()}
    universe = {t: sorted(g["ncrna_id"].unique()) for t, g in assoc.groupby("ncrna_type")}
    known_all = {(d, t): set(g.ncrna_id) for (d, t), g in assoc.groupby(["disease_id", "ncrna_type"])}
    type_of = assoc.drop_duplicates("ncrna_id").set_index("ncrna_id")["ncrna_type"].to_dict()

    split = pd.read_csv(ROOT / args.split, dtype=str, keep_default_na=False)
    split = split[(split["repeat"] == args.repeat) & (split["fold"] == args.fold)]
    train = split[split["partition"] == "train"][["disease_id", "ncrna_id", "ncrna_type"]].drop_duplicates()
    test = split[split["partition"] == "test"][["disease_id", "ncrna_id", "ncrna_type"]].drop_duplicates()
    if args.ncrna_type:
        train = train[train["ncrna_type"] == args.ncrna_type]
        test = test[test["ncrna_type"] == args.ncrna_type]
    if train.empty or test.empty:
        import json as _json
        Path(ROOT / args.out).write_text(_json.dumps({"split": args.split, "repeat": args.repeat, "fold": args.fold, "ncrna_type": args.ncrna_type or "all", "empty": True, "note": "No pairs of this ncRNA type in this split/fold."}, indent=2) + "\n", encoding="utf-8")
        return 0

    # Training-only graph/features.
    ncrna_diseases = defaultdict(set)
    disease_ncrnas = defaultdict(set)
    ncrna_degree = defaultdict(int)
    host_of = {}
    host_path = ROOT / "data/interim/circrna_host_genes.csv"
    if host_path.exists():
        hdf = pd.read_csv(host_path, dtype=str, keep_default_na=False)
        host_of = {row.ncrna_id: row.host_gene for row in hdf.itertuples() if row.host_gene}
    host_diseases = defaultdict(set)
    host_degree = defaultdict(int)
    family_diseases = defaultdict(set)
    family_degree = defaultdict(int)
    for row in train.itertuples():
        ncrna_diseases[row.ncrna_id].add(row.disease_id)
        disease_ncrnas[row.disease_id].add(row.ncrna_id)
        ncrna_degree[row.ncrna_id] += 1
        family = family_of.get(row.ncrna_id, "")
        if family:
            family_diseases[family].add(row.disease_id)
            family_degree[family] += 1
        host = host_of.get(row.ncrna_id, "")
        if host:
            host_diseases[host].add(row.disease_id)
            host_degree[host] += 1

    def features(disease: str, ncrna: str, exclude_target: bool = False) -> list[float]:
        diseases = set(ncrna_diseases.get(ncrna, set()))
        if exclude_target:
            diseases.discard(disease)
        deg = ncrna_degree.get(ncrna, 0) - (1 if disease in ncrna_diseases.get(ncrna, set()) else 0)
        if deg < 0:
            deg = 0
        if diseases:
            mesh = sorted((jaccard(disease_anc.get(disease, set()), disease_anc.get(d, set())) for d in diseases), reverse=True)
            name = sorted((jaccard(disease_tok.get(disease, set()), disease_tok.get(d, set())) for d in diseases), reverse=True)
            max_mesh, mean_mesh = mesh[0], sum(mesh) / len(mesh)
            max_name, mean_name = name[0], sum(name) / len(name)
            mesh_top5 = sum(mesh[:5])
            mesh_top10 = sum(mesh[:10])
            name_top10 = sum(name[:10])
            near10 = sum(1 for x in mesh[:10] if x > 0)
        else:
            max_mesh = mean_mesh = max_name = mean_name = 0.0
            mesh_top5 = mesh_top10 = name_top10 = 0.0
            near10 = 0
        family = family_of.get(ncrna, "")
        fam_diseases = set(family_diseases.get(family, set()))
        if exclude_target:
            fam_diseases.discard(disease)
        if fam_diseases:
            fam_sims = sorted((jaccard(disease_anc.get(disease, set()), disease_anc.get(d, set())) for d in fam_diseases), reverse=True)
            fam_max = fam_sims[0]
            fam_top5 = sum(fam_sims[:5])
        else:
            fam_max = fam_top5 = 0.0
        fam_deg = family_degree.get(family, 0) - (1 if disease in family_diseases.get(family, set()) else 0)
        host = host_of.get(ncrna, "")
        host_dis = set(host_diseases.get(host, set()))
        if exclude_target:
            host_dis.discard(disease)
        if host_dis:
            host_sims = sorted((jaccard(disease_anc.get(disease, set()), disease_anc.get(d, set())) for d in host_dis), reverse=True)
            host_max = host_sims[0]
            host_top5 = sum(host_sims[:5])
        else:
            host_max = host_top5 = 0.0
        host_deg = host_degree.get(host, 0) - (1 if disease in host_diseases.get(host, set()) else 0)
        return [float(deg), float(len(diseases)), max_mesh, mean_mesh, max_name, mean_name,
                mesh_top5, mesh_top10, name_top10, float(near10),
                float(max(fam_deg, 0)), fam_max, fam_top5, float(len(fam_diseases)),
                float(max(host_deg, 0)), host_max, host_top5, float(len(host_dis))] + seq_features.get(ncrna, [0.0] * 83)

    # Train rows: positives + sampled training negatives.
    rows, labels = [], []
    by_type_disease = defaultdict(set)
    for row in train.itertuples():
        by_type_disease[(row.disease_id, row.ncrna_type)].add(row.ncrna_id)
    for row in train.itertuples():
        rows.append(features(row.disease_id, row.ncrna_id, exclude_target=True))
        labels.append(1)
        candidates = [n for n in universe[row.ncrna_type] if n not in disease_ncrnas[row.disease_id]]
        rng.shuffle(candidates)
        for ncrna in candidates[: args.neg_per_pos]:
            rows.append(features(row.disease_id, ncrna))
            labels.append(0)
    X = np.asarray(rows, dtype=float)
    y = np.asarray(labels, dtype=int)
    if args.model == "logistic":
        model = make_pipeline(
            StandardScaler(),
            LogisticRegression(C=args.c, max_iter=3000, class_weight="balanced", random_state=args.seed),
        )
    else:
        model = HistGradientBoostingClassifier(
            max_iter=300,
            learning_rate=0.05,
            max_leaf_nodes=15,
            l2_regularization=1.0,
            random_state=args.seed,
        )
    model.fit(X, y)

    def rank_of(target_score: float, base_scores: np.ndarray) -> float:
        greater = int((base_scores > target_score).sum())
        equal = int((base_scores == target_score).sum())
        return greater + 1.0 + equal / 2.0

    results = {"content": defaultdict(lambda: {"mrr": [], "h10": [], "h50": [], "pct": []}),
               "popularity": defaultdict(lambda: {"mrr": [], "h10": [], "h50": [], "pct": []})}
    for disease, group in test.groupby("disease_id"):
        for ncrna_type, tg in group.groupby("ncrna_type"):
            known = known_all.get((disease, ncrna_type), set())
            base = [n for n in universe[ncrna_type] if n not in known]
            if not base:
                continue
            base_feat = np.asarray([features(disease, n) for n in base], dtype=float)
            base_content = model.predict_proba(base_feat)[:, 1]
            base_pop = np.asarray([ncrna_degree.get(n, 0) for n in base], dtype=float)
            for row in tg.itertuples():
                target_feat = np.asarray([features(disease, row.ncrna_id)], dtype=float)
                target_content = float(model.predict_proba(target_feat)[0, 1])
                target_pop = float(ncrna_degree.get(row.ncrna_id, 0))
                for key, target, base_scores in [
                    ("content", target_content, base_content),
                    ("popularity", target_pop, base_pop),
                ]:
                    rank = rank_of(target, base_scores)
                    n = len(base) + 1
                    results[key][disease]["mrr"].append(1.0 / rank)
                    results[key][disease]["h10"].append(1.0 if rank <= 10 else 0.0)
                    results[key][disease]["h50"].append(1.0 if rank <= 50 else 0.0)
                    results[key][disease]["pct"].append(1.0 - (rank - 1) / (n - 1) if n > 1 else 1.0)

    def summarize(key: str) -> dict:
        per = results[key]
        return {
            "n_test_pairs": int(len(test)),
            "n_test_diseases": int(len(per)),
            "macro_mrr": float(np.mean([np.mean(v["mrr"]) for v in per.values() if v["mrr"]])),
            "macro_hits10": float(np.mean([np.mean(v["h10"]) for v in per.values() if v["h10"]])),
            "macro_hits50": float(np.mean([np.mean(v["h50"]) for v in per.values() if v["h50"]])),
            "macro_percentile": float(np.mean([np.mean(v["pct"]) for v in per.values() if v["pct"]])),
        }

    out = {
        "per_disease_content": {str(k): float(np.mean(v["mrr"])) for k, v in results["content"].items() if v["mrr"]},
        "per_disease_popularity": {str(k): float(np.mean(v["mrr"])) for k, v in results["popularity"].items() if v["mrr"]},
        "split": args.split,
        "repeat": args.repeat,
        "fold": args.fold,
        "train_pairs": int(len(train)),
        "test_pairs": int(len(test)),
        "neg_per_pos": args.neg_per_pos,
        "model": args.model,
        "ncrna_type": args.ncrna_type or "all",
        "features": ["ncrna_degree_excl_target", "n_diseases", "max_mesh_sim", "mean_mesh_sim", "max_name_sim", "mean_name_sim", "mesh_top5", "mesh_top10", "name_top10", "n_nearby10", "family_degree", "family_max_mesh_sim", "family_top5", "family_n_diseases", "host_degree", "host_max_mesh_sim", "host_top5", "host_n_diseases", "sequence_features_83"],
        "content": summarize("content"),
        "popularity": summarize("popularity"),
        "coefficients": (
            [float(x) for x in model.named_steps["logisticregression"].coef_[0]]
            if args.model == "logistic" else None
        ),
        "note": "Single-fold pilot; test diseases ranked against same-type candidates with other known positives filtered. No test negatives.",
    }
    Path(ROOT / args.out).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
