#!/usr/bin/env python3
"""Build v1.1 association tables from the reconciled mapping."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.data import aggregate_associations


def main() -> int:
    outdir = ROOT / "data/processed/v1.1"
    outdir.mkdir(parents=True, exist_ok=True)
    records = pd.read_csv(ROOT / "data/interim/records_long.csv", dtype=str, keep_default_na=False)
    mapping = pd.read_csv(ROOT / "data/interim/disease_mapping_v1.1.csv", dtype=str, keep_default_na=False)
    mapping = mapping[
        ["raw_disease_name", "concept_id", "concept_type", "concept_name", "final_doid", "mesh_id_canonical", "mapping_relation"]
    ]
    mapped = records.merge(mapping, left_on="disease_name", right_on="raw_disease_name", how="left")
    for col in ["concept_id", "concept_type", "concept_name", "final_doid", "mesh_id_canonical", "mapping_relation"]:
        mapped[col] = mapped[col].fillna("").astype(str).str.strip()
    mapped = mapped[mapped["concept_id"].ne("")].copy()
    mesh_tree = json.load(open(ROOT / "data/interim/mesh_tree.json", encoding="utf-8"))
    doid_by_concept = mapping.drop_duplicates("concept_id").set_index("concept_id")["final_doid"].to_dict()
    concept_names = mapping.drop_duplicates("concept_id").set_index("concept_id")["concept_name"].to_dict()

    def write_tier(frame: pd.DataFrame, disease_id: pd.Series, filename: str) -> pd.DataFrame:
        subset = frame.copy()
        subset["disease_id"] = disease_id.loc[subset.index].values
        associations = aggregate_associations(subset, by_doid=True)
        associations["disease_id_type"] = associations["disease_id"].astype(str).str.split(":").str[0]
        associations["mesh_tree"] = associations["disease_id"].map(
            lambda value: ";".join(mesh_tree.get(str(value).split(":", 1)[1], [])) if str(value).startswith("MESH:") else ""
        )
        associations["concept_name"] = associations["disease_id"].map(concept_names).fillna("")
        associations["doid"] = associations["disease_id"].map(doid_by_concept).fillna("")
        associations.to_csv(outdir / filename, index=False)
        return associations

    all_assoc = write_tier(mapped, mapped["concept_id"], "associations_v1.csv")
    mesh = mapped["concept_type"].eq("MESH")
    doid = mapped["final_doid"].ne("")
    strict = doid & mapped["mapping_relation"].isin(["exact", "synonym"])
    local = mapped["concept_type"].eq("LOCAL")
    mesh_assoc = write_tier(mapped[mesh], mapped.loc[mesh, "concept_id"], "associations_mesh_v1.csv")
    doid_assoc = write_tier(mapped[doid], mapped.loc[doid, "final_doid"], "associations_doid_v1.csv")
    strict_assoc = write_tier(mapped[strict], mapped.loc[strict, "final_doid"], "associations_doid_strict_v1.csv")
    local_assoc = write_tier(mapped[local], mapped.loc[local, "concept_id"], "associations_local_v1.csv")
    for prefix, table in (("mesh", mesh_assoc), ("doid", doid_assoc), ("doid_strict", strict_assoc), ("hybrid", all_assoc)):
        table[table["evidence_main"] == 1].copy().to_csv(outdir / f"associations_{prefix}_main_v1.csv", index=False)

    report = {
        "records": int(len(records)),
        "hybrid_pairs": int(len(all_assoc)),
        "mesh_pairs": int(len(mesh_assoc)),
        "mesh_main_pairs": int((mesh_assoc["evidence_main"] == 1).sum()),
        "doid_pairs": int(len(doid_assoc)),
        "doid_main_pairs": int((doid_assoc["evidence_main"] == 1).sum()),
        "doid_strict_pairs": int(len(strict_assoc)),
        "doid_strict_main_pairs": int((strict_assoc["evidence_main"] == 1).sum()),
        "local_pairs": int(len(local_assoc)),
        "by_type": {k: int(v) for k, v in all_assoc.groupby("ncrna_type").size().items()},
    }
    (outdir / "harmonization_report_v1.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
