#!/usr/bin/env python3
"""One GraphSAGE-style/MLP link-prediction iteration, fixed gate."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261112
torch.manual_seed(SEED); np.random.seed(SEED); random.seed(SEED)


def h(text: str, mod: int) -> int:
    return int(hashlib.md5(str(text).encode()).hexdigest()[:8], 16) % mod


def rank_of(target: float, base: np.ndarray) -> float:
    greater = int((base > target).sum()); equal = int((base == target).sum())
    return greater + 1.0 + equal / 2.0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--repeat", default="0")
    ap.add_argument("--fold", default="0")
    ap.add_argument("--hidden", type=int, default=64)
    ap.add_argument("--epochs", type=int, default=80)
    args = ap.parse_args()

    assoc = pd.read_csv(ROOT / "data/processed/v1.1/associations_mesh_main_v1.csv", dtype=str, keep_default_na=False)
    assoc = assoc[["ncrna_id", "ncrna_type", "disease_id", "disease_name", "mesh_tree"]].drop_duplicates()
    entities = pd.read_csv(ROOT / "data/processed/v1.1/entities_mesh_main_v1.csv", dtype=str, keep_default_na=False)
    dmeta = entities[entities.entity_type == "disease"].drop_duplicates("entity_id").set_index("entity_id")
    split = pd.read_csv(ROOT / args.split, dtype=str, keep_default_na=False)
    split = split[(split.repeat == args.repeat) & (split.fold == args.fold)]

    ncrnas = sorted(assoc.ncrna_id.unique()); diseases = sorted(assoc.disease_id.unique())
    ni = {n: i for i, n in enumerate(ncrnas)}; di = {d: i for i, d in enumerate(diseases)}
    nn_, nd = len(ncrnas), len(diseases); off = nn_; total = nn_ + nd
    type_of = assoc.drop_duplicates("ncrna_id").set_index("ncrna_id").ncrna_type.to_dict()
    types = sorted(assoc.ncrna_type.unique()); tidx = {t: i for i, t in enumerate(types)}
    known = assoc.groupby("disease_id").ncrna_id.agg(set).to_dict()
    train = split[split.partition == "train"][["disease_id", "ncrna_id", "ncrna_type"]].drop_duplicates()
    ddeg = train.groupby("disease_id").size().to_dict(); ndeg = train.groupby("ncrna_id").size().to_dict()
    seq = {}
    sp = ROOT / "data/interim/ncrna_sequence_features_v2.csv"
    if sp.exists():
        sdf = pd.read_csv(sp, dtype=str, keep_default_na=False)
        for r in sdf.itertuples(): seq[r.ncrna_id] = np.asarray([float(x) for x in r[2:]], dtype=np.float32)

    nfeat = np.zeros((nn_, 87), dtype=np.float32)
    for n in ncrnas:
        nfeat[ni[n], tidx[type_of[n]]] = 1.0
        nfeat[ni[n], 3] = math.log1p(ndeg.get(n, 0))
        if n in seq: nfeat[ni[n], 4:] = seq[n]
    dfeat = np.zeros((nd, 99), dtype=np.float32)
    for d in diseases:
        r = dmeta.loc[d]
        for tree in str(r.mesh_tree).split(";"):
            tree = tree.strip()
            if not tree: continue
            parts = tree.split(".")
            for i in range(1, len(parts) + 1): dfeat[di[d], h(".".join(parts[:i]), 64)] += 1
        for tok in str(r.disease_name).lower().split(): dfeat[di[d], 64 + h(tok, 32)] += 1
        dfeat[di[d], 96] = 1.0 if str(r.is_cancer).lower() == "true" else 0.0
        dfeat[di[d], 97] = 1.0 if str(r.is_neoplasm).lower() == "true" else 0.0
        dfeat[di[d], 98] = math.log1p(ddeg.get(d, 0))
    nfeat = torch.tensor((nfeat - nfeat.mean(0)) / (nfeat.std(0) + 1e-6))
    dfeat = torch.tensor((dfeat - dfeat.mean(0)) / (dfeat.std(0) + 1e-6))

    edges = []
    for r in train.itertuples():
        u, v = ni[r.ncrna_id], off + di[r.disease_id]
        edges += [(u, v), (v, u)]
    edges += [(i, i) for i in range(total)]
    ei = torch.tensor(edges, dtype=torch.long).t().contiguous()
    row, col = ei
    deg = torch.zeros(total); deg.index_add_(0, row, torch.ones(row.numel())); deg = deg.clamp(min=1)
    norm = 1.0 / (deg[row].sqrt() * deg[col].sqrt())

    class Net(nn.Module):
        def __init__(self, hidden):
            super().__init__()
            self.n_self = nn.Linear(87, hidden); self.n_nei = nn.Linear(99, hidden)
            self.d_self = nn.Linear(99, hidden); self.d_nei = nn.Linear(87, hidden)
            self.n_merge = nn.Linear(2 * hidden, hidden); self.d_merge = nn.Linear(2 * hidden, hidden)
        def forward(self):
            n_self = F.relu(self.n_self(nfeat)); d_self = F.relu(self.d_self(dfeat))
            # mean neighbour features, vectorized
            n_nei = torch.zeros_like(n_self); d_nei = torch.zeros_like(d_self)
            rr, cc = ei
            mask_n = (rr < nn_) & (cc >= off)
            n_idx, d_idx = rr[mask_n], cc[mask_n] - off
            if n_idx.numel():
                n_nei.index_add_(0, n_idx, d_self[d_idx])
                d_nei.index_add_(0, d_idx, n_self[n_idx])
                n_nei = n_nei / 2.0
                d_nei = d_nei / 2.0
            n = F.normalize(self.n_merge(torch.cat([n_self, n_nei], 1)), dim=1)
            d = F.normalize(self.d_merge(torch.cat([d_self, d_nei], 1)), dim=1)
            return n, d

    def evaluate(part: str, model: Net):
        sub = split[split.partition == part][["disease_id", "ncrna_id", "ncrna_type"]].drop_duplicates()
        model.eval()
        with torch.no_grad(): nemb, demb = model()
        per = {}; pop_per = {}; rnd = []
        for disease, group in sub.groupby("disease_id"):
            t = group.iloc[0].ncrna_type
            c = cand_pool.get((disease, t), [])
            if not c: continue
            base_graph = (nemb[[ni[n] for n in c]] @ demb[di[disease]]).numpy()
            base_pop = np.asarray([ndeg.get(n, 0) for n in c], dtype=float)
            gv, pv = [], []
            for r in group.itertuples():
                gs = float((nemb[ni[r.ncrna_id]] @ demb[di[disease]]).item())
                ps = float(ndeg.get(r.ncrna_id, 0))
                gv.append(1.0 / rank_of(gs, base_graph)); pv.append(1.0 / rank_of(ps, base_pop))
                rnd.append((math.log(len(c) + 1) + 0.5772156649) / (len(c) + 1))
            per[disease] = np.mean(gv); pop_per[disease] = np.mean(pv)
        return per, pop_per, float(np.mean(rnd)) if rnd else None

    model = Net(args.hidden); opt = torch.optim.Adam(model.parameters(), lr=0.01, weight_decay=1e-4)
    best_val = -1; best_state = None
    pos = [(ni[r.ncrna_id], off + di[r.disease_id]) for r in train.itertuples()]
    by_type = {t: [n for n in ncrnas if type_of[n] == t] for t in types}
    cand_pool = {
        (d, t): [n for n in by_type[t] if n not in known.get(d, set())]
        for d in diseases for t in types
    }
    dtype_of = train.drop_duplicates("disease_id").set_index("disease_id").ncrna_type.to_dict()
    for epoch in range(args.epochs):
        model.train(); opt.zero_grad(); nemb, demb = model()
        pn = torch.tensor([p[0] for p in pos]); pd_ = torch.tensor([p[1] for p in pos])
        negn, negd = [], []
        for p in pos:
            d = diseases[p[1] - off]; cand = cand_pool.get((d, dtype_of[d]), [])
            if cand:
                negn.append(ni[random.choice(cand)]); negd.append(p[1])
        if not negn: break
        pos_s = (nemb[pn] * demb[pd_ - off]).sum(1)
        neg_s = (nemb[torch.tensor(negn)] * demb[torch.tensor(negd) - off]).sum(1)
        loss = F.binary_cross_entropy_with_logits(torch.cat([pos_s, neg_s]), torch.cat([torch.ones_like(pos_s), torch.zeros_like(neg_s)]))
        loss.backward(); opt.step()
        if (epoch + 1) % 5 == 0:
            val, _, _ = evaluate("val", model)
            if val:
                v = float(np.mean(list(val.values())))
                if v > best_val:
                    best_val = v; best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
    if best_state: model.load_state_dict(best_state)
    test, pop, rnd = evaluate("test", model)
    diffs = [test[d] - pop[d] for d in test if d in pop]
    rng = np.random.default_rng(SEED)
    boot = [float(np.mean(rng.choice(diffs, len(diffs), replace=True))) for _ in range(1000)] if diffs else []
    out = {
        "split": args.split, "repeat": args.repeat, "fold": args.fold,
        "val_mrr": float(np.mean(list(evaluate("val", model)[0].values()))) if evaluate("val", model)[0] else None,
        "test_mrr": float(np.mean(list(test.values()))) if test else None,
        "popularity_mrr": float(np.mean(list(pop.values()))) if pop else None,
        "random_mrr": rnd,
        "n_test_diseases": len(test),
        "difference": float(np.mean(diffs)) if diffs else None,
        "difference_95ci": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))] if boot else None,
    }
    Path(ROOT / args.out).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
