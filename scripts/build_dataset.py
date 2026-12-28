#!/usr/bin/env python3
"""Build the first harmonized association table.

Prerequisites:
    data/raw/hmdd_v4/alldata_v4.txt
    data/raw/lncrnadisease_v3/website_alldata.tsv
    data/raw/circr2disease_v2/circRNA-disease_entries.xlsx
    data/interim/pubmed_years.json
    data/interim/disease_mapping_v0.csv

Outputs:
    data/interim/records_long.csv
    data/processed/associations_v0.csv
    data/processed/unmapped_disease_rows.csv
    data/processed/harmonization_report.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.data import (
    aggregate_associations,
    coverage_report,
    load_circr2disease,
    load_hmdd,
    load_lncrnadisease,
)


def main() -> int:
    years = str(ROOT / "data/interim/pubmed_years.json")
    frames = [
        load_hmdd(str(ROOT / "data/raw/hmdd_v4/alldata_v4.txt"), years),
        load_lncrnadisease(str(ROOT / "data/raw/lncrnadisease_v3/website_alldata.tsv"), years),
        load_circr2disease(str(ROOT / "data/raw/circr2disease_v2/circRNA-disease_entries.xlsx"), years),
    ]
    records = pd.concat(frames, ignore_index=True)
    records["disease_name"] = records["disease_name"].astype(str).str.strip()
    records = records[records["disease_name"].ne("")]
    records["ncrna_id"] = records["ncrna_id"].astype(str).str.strip()
    records = records[records["ncrna_id"].ne("")]
    # HMDD uses lower-case hsa-mir IDs; keep one convention for joining.
    mask = records["ncrna_type"].eq("miRNA")
    records.loc[mask, "ncrna_id"] = records.loc[mask, "ncrna_id"].str.lower()

    records.to_csv(ROOT / "data/interim/records_long.csv", index=False)

    mapping = pd.read_csv(ROOT / "data/interim/disease_mapping_v0.csv", dtype=str).fillna("")
    mapping = mapping[
        [
            "raw_disease_name",
            "final_doid",
            "final_name",
            "concept_id",
            "concept_type",
            "concept_name",
            "mesh_id_canonical",
            "mapping_relation",
            "match_method",
            "review_status",
            "confidence",
        ]
    ]
    mapped = records.merge(mapping, left_on="disease_name", right_on="raw_disease_name", how="left")
    for column in ["final_doid", "concept_id", "concept_type", "concept_name", "mesh_id_canonical", "mapping_relation"]:
        mapped[column] = mapped[column].fillna("").astype(str).str.strip()
    mapped["is_doid"] = mapped["final_doid"].ne("")
    mapped["is_mesh"] = mapped["concept_type"].eq("MESH")
    mapped["is_any"] = mapped["concept_id"].ne("")
    mapped["main_tier"] = "LOCAL"
    mapped.loc[mapped["is_doid"], "main_tier"] = "DOID"
    mapped.loc[mapped["is_mesh"], "main_tier"] = "MESH"

    mesh_tree_path = ROOT / "data/interim/mesh_tree.json"
    mesh_tree = json.load(open(mesh_tree_path, encoding="utf-8")) if mesh_tree_path.exists() else {}

    unmapped = mapped[~mapped["is_doid"]].copy()
    unmapped.to_csv(ROOT / "data/processed/unmapped_doid_rows.csv", index=False)

    def write_tier(frame: pd.DataFrame, disease_id: pd.Series, name: str) -> pd.DataFrame:
        subset = frame.copy()
        subset["disease_id"] = disease_id.loc[subset.index].values
        associations = aggregate_associations(subset, by_doid=True)
        associations["disease_id_type"] = associations["disease_id"].astype(str).str.split(":").str[0]
        associations["mesh_tree"] = associations["disease_id"].map(
            lambda value: ";".join(mesh_tree.get(str(value).split(":", 1)[1], []))
            if str(value).startswith("MESH:")
            else ""
        )
        concept_names = mapping.drop_duplicates("concept_id").set_index("concept_id")["concept_name"].to_dict()
        concept_doids = mapping.drop_duplicates("concept_id").set_index("concept_id")["final_doid"].to_dict()
        associations["concept_name"] = associations["disease_id"].map(concept_names).fillna("")
        associations["doid"] = associations["disease_id"].map(concept_doids).fillna("")
        associations.to_csv(ROOT / "data/processed" / name, index=False)
        return associations

    all_associations = write_tier(mapped[mapped["is_any"]], mapped["concept_id"], "associations_v0.csv")
    mesh_pairs = mapped["concept_type"].eq("MESH")
    mesh_associations = write_tier(
        mapped[mesh_pairs], mapped.loc[mesh_pairs, "concept_id"], "associations_mesh_v1.csv"
    )
    doid_pairs = mapped["is_doid"]
    doid_associations = write_tier(
        mapped[doid_pairs], mapped.loc[doid_pairs, "final_doid"], "associations_doid_v1.csv"
    )
    strict_pairs = doid_pairs & mapped["mapping_relation"].isin(["exact", "synonym"])
    doid_strict_associations = write_tier(
        mapped[strict_pairs], mapped.loc[strict_pairs, "final_doid"], "associations_doid_strict_v1.csv"
    )
    local_pairs = mapped["concept_type"].eq("LOCAL")
    local_associations = write_tier(
        mapped[local_pairs], mapped.loc[local_pairs, "concept_id"], "associations_local_v1.csv"
    )
    for prefix, table in (("mesh", mesh_associations), ("doid", doid_associations), ("doid_strict", doid_strict_associations), ("hybrid", all_associations)):
        main = table[table["evidence_main"] == 1].copy()
        main.to_csv(ROOT / "data/processed" / f"associations_{prefix}_main_v1.csv", index=False)

    coverage = coverage_report(records, mapping)
    coverage.to_csv(ROOT / "data/processed/coverage_by_source.csv", index=False)

    report = {
        "records": int(len(records)),
        "doid_records": int(mapped["is_doid"].sum()),
        "mesh_records": int(mapped["is_mesh"].sum()),
        "any_id_records": int(len(mapped)),
        "doid_unmapped_records": int(len(unmapped)),
        "doid_pairs": int(len(doid_associations)),
        "mesh_pairs": int(len(mesh_associations)),
        "mesh_main_pairs": int((mesh_associations["evidence_main"] == 1).sum()),
        "doid_main_pairs": int((doid_associations["evidence_main"] == 1).sum()),
        "doid_strict_pairs": int(len(doid_strict_associations)),
        "doid_strict_main_pairs": int((doid_strict_associations["evidence_main"] == 1).sum()),
        "hybrid_pairs": int(len(all_associations)),
        "hybrid_main_pairs": int((all_associations["evidence_main"] == 1).sum()),
        "local_pairs": int(len(local_associations)),
        "doid_record_coverage": float(mapped["is_doid"].sum() / max(len(records), 1)),
        "mesh_record_coverage": float(mapped["is_mesh"].sum() / max(len(records), 1)),
        "any_id_record_coverage": float(len(mapped) / max(len(records), 1)),
        "by_source_doid": coverage.to_dict(orient="records"),
        "id_type_counts": all_associations["disease_id_type"].value_counts().to_dict(),
        "ncrna_type_counts": records["ncrna_type"].value_counts().to_dict(),
        "year_missing": int((records["year"] == 0).sum()),
        "year_min": int(records.loc[records["year"] > 0, "year"].min()) if (records["year"] > 0).any() else None,
        "year_max": int(records.loc[records["year"] > 0, "year"].max()) if (records["year"] > 0).any() else None,
    }
    with open(ROOT / "data/processed/harmonization_report.json", "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
