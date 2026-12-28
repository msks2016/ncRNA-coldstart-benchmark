#!/usr/bin/env python3
"""Draw a stratified 20% independent-review sample from auto_839."""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
N = 168
SEED = 20261111


def allocate(counts: dict[str, int], n: int) -> dict[str, int]:
    total = sum(counts.values())
    raw = {k: n * v / total for k, v in counts.items()}
    alloc = {k: max(1, math.floor(v)) for k, v in raw.items()}
    while sum(alloc.values()) > n:
        key = max((k for k in alloc if alloc[k] > 1), key=lambda k: alloc[k] - raw[k])
        alloc[key] -= 1
    while sum(alloc.values()) < n:
        key = max(raw, key=lambda k: raw[k] - alloc[k])
        alloc[key] += 1
    return alloc


def main() -> int:
    d = pd.read_csv(ROOT / "data/curation/auto_839_human_review.csv", dtype=str, keep_default_na=False)
    d["nrec"] = pd.to_numeric(d["n_records_total"], errors="coerce").fillna(0).astype(int)
    d["bin"] = pd.cut(d["nrec"], bins=[0, 1, 4, 10, 10**9], labels=["1", "2-4", "5-10", "11+"]).astype(str)
    d["stratum"] = d["concept_type"] + "|" + d["bin"]
    counts = d["stratum"].value_counts().to_dict()
    alloc = allocate(counts, N)
    rng = random.Random(SEED)
    picked = []
    for stratum, take in sorted(alloc.items()):
        idx = list(d[d["stratum"] == stratum].index)
        rng.shuffle(idx)
        picked.extend(idx[:take])
    sample = d.loc[picked].copy()
    sample = sample.sort_values(["stratum", "n_records_total", "raw_disease_name"], ascending=[True, False, True])
    out = pd.DataFrame({
        "raw_disease_name": sample["raw_disease_name"],
        "stratum": sample["stratum"],
        "n_records_total": sample["n_records_total"],
        "human_decision": "",
        "human_concept": "",
        "human_doid": "",
        "human_relation": "",
        "human_notes": "",
        "reviewer_id": "",
        "reviewed_at": "",
    })
    path = ROOT / "data/curation/human_review_return/reviewer_A/auto_839_sample20.csv"
    out.to_csv(path, index=False)
    names = out[["raw_disease_name", "stratum", "n_records_total"]]
    names.to_csv(ROOT / "data/curation/human_review_return/reviewer_A/auto_839_sample20_names.csv", index=False)
    summary = {
        "population": int(len(d)),
        "sample": int(len(out)),
        "fraction": len(out) / len(d),
        "seed": SEED,
        "strata": counts,
        "allocated": alloc,
        "file": str(path.relative_to(ROOT)),
    }
    (ROOT / "data/processed/auto_839_sample20_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
