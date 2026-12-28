#!/usr/bin/env python3
"""Independent MeSH/DOID cancer QC.

Circularity: if a MeSH ID was inherited from the DOID cross-reference, comparing
the two tests the ontology's internal consistency. This script therefore reports
a separate result for rows where the raw string has its own MeSH lookup result.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.doid import DoidIndex


def main() -> int:
    mapping = pd.read_csv(ROOT / "data/interim/disease_mapping_v0.csv", dtype=str, keep_default_na=False)
    records = pd.read_csv(ROOT / "data/interim/records_long.csv", dtype=str, keep_default_na=False)
    tree = json.load(open(ROOT / "data/interim/mesh_tree.json", encoding="utf-8"))
    index = DoidIndex.from_obo(str(ROOT / "data/raw/doid/doid.obo"))

    pair_counts = (
        records.groupby("disease_name")
        .apply(lambda group: len(group[["ncrna_type", "ncrna_id"]].drop_duplicates()))
        .to_dict()
    )
    mapping["n_pairs_total"] = mapping["raw_disease_name"].map(pair_counts).fillna(0).astype(int)
    rows = []
    for row in mapping.itertuples():
        doid = str(row.final_doid).strip()
        raw_mesh = str(row.mesh_id).strip()
        canonical_mesh = str(row.mesh_id_canonical).strip()
        if not doid or not raw_mesh:
            continue
        doid_cancer = doid == "DOID:162" or "DOID:162" in index.ancestors(doid)
        doid_neoplasm = doid == "DOID:14566" or "DOID:14566" in index.ancestors(doid)
        doid_benign = doid == "DOID:0060072" or "DOID:0060072" in index.ancestors(doid)
        mesh_neoplasm = any(t == "C04" or t.startswith("C04.") for t in tree.get(raw_mesh, []))
        rows.append({
            "raw_disease_name": row.raw_disease_name,
            "final_doid": doid,
            "raw_mesh_id": raw_mesh,
            "canonical_mesh_id": canonical_mesh,
            "independent_mesh": raw_mesh != "",
            "inherited_mesh": bool(canonical_mesh and raw_mesh != canonical_mesh),
            "doid_cancer": bool(doid_cancer),
            "doid_neoplasm": bool(doid_neoplasm),
            "doid_benign": bool(doid_benign),
            "mesh_neoplasm": bool(mesh_neoplasm),
            "concordant_neoplasm": bool(doid_neoplasm) == bool(mesh_neoplasm),
            "n_pairs_total": int(row.n_pairs_total),
            "n_records_total": int(row.n_records_total),
        })
    df = pd.DataFrame(rows)

    def summarize(frame: pd.DataFrame) -> dict:
        total_pairs = int(frame.n_pairs_total.sum())
        total_records = int(frame.n_records_total.sum())
        return {
            "rows": int(len(frame)),
            "pairs": total_pairs,
            "records": total_records,
            "neoplasm_concordance_rows": float(frame.concordant_neoplasm.mean()) if len(frame) else None,
            "neoplasm_concordance_pairs": float(frame.loc[frame.concordant_neoplasm, "n_pairs_total"].sum() / total_pairs) if total_pairs else None,
            "neoplasm_concordance_records": float(frame.loc[frame.concordant_neoplasm, "n_records_total"].sum() / total_records) if total_records else None,
            "discordant": int((~frame.concordant_neoplasm).sum()),
            "discordant_doid_benign": int(((~frame.concordant_neoplasm) & frame.doid_benign).sum()),
        }

    independent = df[df.independent_mesh]
    inherited = df[df.inherited_mesh]
    summary = {
        "independent": summarize(independent),
        "inherited": summarize(inherited),
        "discordant_examples": independent.loc[~independent.concordant_neoplasm, ["raw_disease_name", "final_doid", "raw_mesh_id", "doid_cancer", "doid_benign", "mesh_neoplasm", "n_pairs_total"]].head(30).to_dict(orient="records"),
    }
    outdir = ROOT / "data/processed"
    df.to_csv(outdir / "mesh_doid_cancer_concordance.csv", index=False)
    (outdir / "mesh_doid_cancer_concordance.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2)[:5000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
