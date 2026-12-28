#!/usr/bin/env python3
"""Write per-ncRNA-type tables for the main MeSH tier.

The three databases are confounded with ncRNA type (HMDD=miRNA,
LncRNADisease=lncRNA, CircR2Disease=circRNA), so type-specific models are the
primary guard against a database-of-origin shortcut.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--associations", default="data/processed/associations_mesh_main_v1.csv")
    parser.add_argument("--entities", default="data/processed/entities_mesh_main_v1.csv")
    parser.add_argument("--outdir", default="data/processed")
    parser.add_argument("--prefix", default="associations_mesh")
    parser.add_argument("--entity-prefix", default="entities_mesh")
    args = parser.parse_args()
    assoc = pd.read_csv(ROOT / args.associations, dtype=str, keep_default_na=False)
    entities = pd.read_csv(ROOT / args.entities, dtype=str, keep_default_na=False)
    outdir = ROOT / args.outdir
    for ncrna_type, group in assoc.groupby("ncrna_type"):
        ids = set(group["ncrna_id"])
        subset_entities = entities[
            ((entities["entity_type"] == "ncrna") & (entities["entity_id"].isin(ids)))
            | (entities["entity_type"] == "disease")
        ]
        assoc_path = outdir / f"{args.prefix}_{ncrna_type}_main_v1.csv"
        ent_path = outdir / f"{args.entity_prefix}_{ncrna_type}_main_v1.csv"
        group.to_csv(assoc_path, index=False)
        subset_entities.to_csv(ent_path, index=False)
        print(ncrna_type, len(group), "pairs", len(subset_entities), "entities", "->", assoc_path.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
