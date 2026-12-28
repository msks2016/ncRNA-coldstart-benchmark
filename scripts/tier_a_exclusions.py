#!/usr/bin/env python3
"""Report what Tier A (MeSH) excludes relative to the hybrid data layer."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    hybrid = pd.read_csv(ROOT / "data/processed/associations_v0.csv", dtype=str, keep_default_na=False)
    mesh = pd.read_csv(ROOT / "data/processed/associations_mesh_v1.csv", dtype=str, keep_default_na=False)
    key = ["ncrna_type", "ncrna_id", "disease_id"]
    hybrid["_key"] = list(map(tuple, hybrid[key].values.tolist()))
    mesh["_key"] = list(map(tuple, mesh[key].values.tolist()))
    mesh_keys = set(mesh["_key"])
    hybrid["in_tier_a"] = hybrid["_key"].isin(mesh_keys)
    hybrid["year"] = pd.to_numeric(hybrid["year"], errors="coerce").fillna(0).astype(int)
    rows = []
    for ncrna_type, group in hybrid.groupby("ncrna_type"):
        excluded = group[~group["in_tier_a"]]
        rows.append({
            "ncrna_type": ncrna_type,
            "hybrid_pairs": int(len(group)),
            "tier_a_pairs": int(group["in_tier_a"].sum()),
            "excluded_pairs": int(len(excluded)),
            "excluded_fraction": float(len(excluded) / len(group)) if len(group) else None,
            "excluded_diseases": int(excluded["disease_id"].nunique()),
            "excluded_median_disease_degree": float(excluded.groupby("disease_id").size().median()) if len(excluded) else None,
            "excluded_median_year": float(excluded["year"].median()) if len(excluded) else None,
        })
    summary = pd.DataFrame(rows)
    summary.to_csv(ROOT / "data/processed/tier_a_exclusions.csv", index=False)
    excluded = hybrid[~hybrid["in_tier_a"]]
    excluded.groupby("disease_id").size().sort_values(ascending=False).head(50).reset_index(name="excluded_pairs").to_csv(
        ROOT / "data/processed/tier_a_excluded_diseases.csv", index=False
    )
    print(summary.to_string(index=False))
    print("total excluded", int((~hybrid["in_tier_a"]).sum()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
