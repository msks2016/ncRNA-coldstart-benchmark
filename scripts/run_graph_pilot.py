#!/usr/bin/env python3
"""Two-layer bipartite GCN pilot on a v1.1 split.

Training edges only. Test edges never enter the graph. Disease nodes get
ontology/name features so a cold disease is representable, but a cold disease
has no training neighbours and therefore tests whether graph propagation
transfers.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

ROOT = Path(__file__).resolve().parents[1]


def stable_hash(text: str, mod: int) -> int:
    return int(hashlib.md5(str(text).encode("utf-8")).hexdigest()[:8], 16) % mod


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", default="splits/v1.1/random/assignments.csv")
    parser.add_argument("--assoc", default="data/processed/v1.1/associations_mesh_main_v1.csv")
    parser.add_argument("--entities", default="data/processed/v1.1/entities_mesh_main_v1.csv")
    parser.add_argument("--repeat", default="0")
    parser.add_argument("--fold", default="0")
    parser.add_argument("--hidden", type=int, default=64)
    parser.add_argument("--epochs", type=int, default=60)
    parser.add_argument("--out", default="data/processed/v1.1/graph_pilot_random.json")
    args = parser.parse_args()
    torch.manual_seed(20261112); np.random.seed(20261112); random.seed(20261112)

    assoc = pd.read_csv(ROOT / args.assoc, dtype=str, keep_default_na=False)
    assoc = assoc[["ncrna_id", "ncrna_type", "disease_id", "disease_name", "mesh_tree"]].drop_duplicates()
    entities = pd.read_csv(ROOT / args.entities, dtype=str, keep_default_na=False)
    disease_meta = entities[entities["entity_type"] == "disease"].drop_duplicates("entity_id").set_index("entity_id")
    split = pd.read_csv(ROOT / args.split, dtype=str, keep_default_na=False)
    split = split[(split["repeat"] == args.repeat) & (split["fold"] == args.fold)]
    train = split[split["partition"] == "train"][["disease_id", "ncrna_id", "ncrna_type"]].drop_duplicates()
    test = split[split["partition"] == "test"][["disease_id", "ncrna_id", "ncrna_type"]].drop_duplicates()

    ncrnas = sorted(assoc["ncrna_id"].unique())
    diseases = sorted(assoc["disease_id"].unique())
    n_index = {n: i for i, n in enumerate(ncrnas)}
    d_index = {d: i for i, d in enumerate(diseases)}
    n_nodes, d_nodes = len(ncrnas), len(diseases)
    n_offset = 0; d_offset = n_nodes
    total = n_nodes + d_nodes

    ncrna_type_map = assoc.drop_duplicates("ncrna_id").set_index("ncrna_id")["ncrna_type"].to_dict()
    disease_known = assoc.groupby("disease_id")["ncrna_id"].agg(set).to_dict()
    disease_type = train.drop_duplicates("disease_id").set_index("disease_id")["ncrna_type"].to_dict()
    seq = {}
    seq_path = ROOT / "data/interim/ncrna_sequence_features_v2.csv"
    if seq_path.exists():
        sdf = pd.read_csv(seq_path, dtype=str, keep_default_na=False)
        for row in sdf.itertuples():
            seq[row.ncrna_id] = np.asarray([float(x) for x in row[2:]], dtype=np.float32)

    deg_n = train.groupby("ncrna_id").size().to_dict()
    deg_d = train.groupby("disease_id").size().to_dict()
    type_set = sorted(assoc["ncrna_type"].unique())
    type_idx = {t: i for i, t in enumerate(type_set)}

    def ncrna_feat(n: str) -> np.ndarray:
        base = np.zeros(4 + 83, dtype=np.float32)
        base[type_idx[ncrna_type_map[n]]] = 1.0
        base[3] = np.log1p(deg_n.get(n, 0))
        s = seq.get(n)
        if s is not None:
            base[4:4 + 83] = s
        return base

    def disease_feat(d: str) -> np.ndarray:
        base = np.zeros(64 + 32 + 3, dtype=np.float32)
        row = disease_meta.loc[d]
        for tree in str(row.mesh_tree).split(";"):
            tree = tree.strip()
            if not tree: continue
            parts = tree.split(".")
            for i in range(1, len(parts) + 1):
                base[stable_hash(".".join(parts[:i]), 64)] += 1.0
        for tok in str(row.disease_name).lower().split():
            base[64 + stable_hash(tok, 32)] += 1.0
        base[96] = 1.0 if str(row.is_cancer).lower() == "true" else 0.0
        base[97] = 1.0 if str(row.is_neoplasm).lower() == "true" else 0.0
        base[98] = np.log1p(deg_d.get(d, 0))
        return base

    features = np.zeros((total, 4 + 83 + 64 + 32 + 3), dtype=np.float32)
    for n in ncrnas:
        features[n_index[n], :87] = ncrna_feat(n)
    for d in diseases:
        features[d_offset + d_index[d], 87:87 + 99] = disease_feat(d)
    features = torch.tensor(features)
    features = (features - features.mean(0, keepdim=True)) / (features.std(0, keepdim=True) + 1e-6)

    edges = []
    for row in train.itertuples():
        u, v = n_index[row.ncrna_id], d_offset + d_index[row.disease_id]
        edges.append((u, v)); edges.append((v, u))
    # Standard GCN self-loops: cold/isolated nodes must still get a feature
    # transform rather than a zero embedding.
    edges.extend((i, i) for i in range(total))
    edge_index = torch.tensor(edges, dtype=torch.long).t().contiguous()
    src, dst = edge_index
    deg = torch.zeros(total)
    deg.index_add_(0, src, torch.ones(src.numel()))
    deg = deg.clamp(min=1)

    class GCN(nn.Module):
        def __init__(self, in_dim, hidden):
            super().__init__()
            self.w1 = nn.Linear(in_dim, hidden)
            self.w2 = nn.Linear(hidden, hidden)
        def forward(self, x, edge_index, deg):
            row, col = edge_index
            norm = 1.0 / (deg[row].sqrt() * deg[col].sqrt())
            x = self.w1(x)
            out = torch.zeros_like(x)
            out.index_add_(0, row, x[col] * norm[:, None])
            x = F.relu(out)
            x = self.w2(x)
            out = torch.zeros_like(x)
            out.index_add_(0, row, x[col] * norm[:, None])
            return F.normalize(out, dim=1)

    model = GCN(features.shape[1], args.hidden)
    opt = torch.optim.Adam(model.parameters(), lr=0.01, weight_decay=1e-4)
    pos = [(n_index[r.ncrna_id], d_offset + d_index[r.disease_id]) for r in train.itertuples()]
    by_type = {t: sorted(assoc.loc[assoc.ncrna_type == t, "ncrna_id"].unique()) for t in type_set}
    for epoch in range(args.epochs):
        model.train(); opt.zero_grad()
        z = model(features, edge_index, deg)
        pos_n = torch.tensor([p[0] for p in pos]); pos_d = torch.tensor([p[1] for p in pos])
        neg_n = []; neg_d = []
        for p in pos:
            d = diseases[p[1] - d_offset]
            known = disease_known.get(d, set())
            cand = [n for n in by_type[disease_type[d]] if n not in known]
            if not cand:
                continue
            for _ in range(2):
                neg_n.append(n_index[random.choice(cand)]); neg_d.append(p[1])
        neg_n = torch.tensor(neg_n); neg_d = torch.tensor(neg_d)
        pos_score = (z[pos_n] * z[pos_d]).sum(1)
        neg_score = (z[neg_n] * z[neg_d]).sum(1)
        loss = F.binary_cross_entropy_with_logits(torch.cat([pos_score, neg_score]), torch.cat([torch.ones_like(pos_score), torch.zeros_like(neg_score)]))
        loss.backward(); opt.step()

    model.eval()
    with torch.no_grad():
        z = model(features, edge_index, deg)
    per = {}
    for disease, group in test.groupby("disease_id"):
        dnode = d_offset + d_index[disease]
        known = disease_known.get(disease, set())
        t = group.iloc[0].ncrna_type
        candidates = [n for n in by_type[t] if n not in known]
        base = torch.stack([z[n_index[n]] for n in candidates]) @ z[dnode]
        base = base.numpy()
        vals = []
        for row in group.itertuples():
            target = float((z[n_index[row.ncrna_id]] * z[dnode]).sum())
            greater = int((base > target).sum()); equal = int((base == target).sum())
            rank = greater + (equal + 1) / 2.0
            vals.append(1.0 / rank)
        per[disease] = np.mean(vals)
    summary = {
        "split": args.split, "repeat": args.repeat, "fold": args.fold,
        "train_pairs": int(len(train)), "test_pairs": int(len(test)),
        "test_diseases": int(test.disease_id.nunique()),
        "macro_mrr": float(np.mean(list(per.values()))) if per else None,
        "note": "Graph contains training edges only; cold diseases have no training neighbours.",
    }
    (ROOT / args.out).write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
