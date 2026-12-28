#!/usr/bin/env python3
"""Merge the 965-case review into a v0.2 working mapping.

Does not create split v1. Ambiguous rows remain without a final DOID.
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
    index = DoidIndex.from_obo(str(ROOT / "data/raw/doid/doid.obo"))
    review = pd.read_csv(ROOT / "data/curation/review_965/review_965_consolidated.csv", dtype=str, keep_default_na=False)
    review = review.set_index("raw_disease_name")
    for idx, row in mapping.iterrows():
        name = row["raw_disease_name"]
        if name not in review.index:
            continue
        decision = str(review.at[name, "review_decision"]).strip().lower()
        doid = str(review.at[name, "review_doid"]).strip()
        relation = str(review.at[name, "mapping_relation"]).strip()
        notes = str(review.at[name, "review_notes"]).strip()
        if decision == "mapped" and doid:
            mapping.at[idx, "final_doid"] = doid
            mapping.at[idx, "final_name"] = index.name(doid)
            mapping.at[idx, "mapping_relation"] = relation or "exact"
            mapping.at[idx, "review_status"] = "reviewed_mapped"
            mapping.at[idx, "match_method"] = "review_965"
            mapping.at[idx, "confidence"] = "0.9"
            mapping.at[idx, "notes"] = notes
        elif decision == "ambiguous":
            mapping.at[idx, "final_doid"] = ""
            mapping.at[idx, "final_name"] = ""
            mapping.at[idx, "mapping_relation"] = ""
            mapping.at[idx, "review_status"] = "ambiguous"
            mapping.at[idx, "notes"] = notes
        elif decision == "unmapped":
            mapping.at[idx, "final_doid"] = ""
            mapping.at[idx, "final_name"] = ""
            mapping.at[idx, "mapping_relation"] = ""
            mapping.at[idx, "review_status"] = "reviewed_unmapped"
            mapping.at[idx, "notes"] = notes

    # Rebuild canonical MeSH crosswalk after corrections.
    doid_mask = mapping["final_doid"].astype(str).str.strip().ne("")
    mesh_id = mapping["mesh_id"].astype(str).str.strip()
    cross = mapping[doid_mask & mesh_id.ne("")][["final_doid", "mesh_id", "n_records_total"]].copy()
    cross["n_records_total"] = pd.to_numeric(cross["n_records_total"], errors="coerce").fillna(0).astype(int)
    canonical = {}
    for doid, group in cross.groupby("final_doid"):
        scores = group.groupby("mesh_id")["n_records_total"].sum().sort_values(ascending=False)
        canonical[doid] = str(scores.index[0])
    mesh_label = {
        row.mesh_id: row.mesh_label
        for row in mapping[mapping["mesh_id"].astype(str).str.strip().ne("")].itertuples()
    }
    concept_id, concept_type, concept_name, basis = [], [], [], []
    for row in mapping.itertuples():
        doid = str(row.final_doid).strip()
        raw_mesh = str(row.mesh_id).strip()
        chosen = canonical.get(doid, raw_mesh) if doid else raw_mesh
        if chosen:
            concept_id.append("MESH:" + chosen)
            concept_type.append("MESH")
            concept_name.append(mesh_label.get(chosen, str(row.mesh_label).strip()))
            basis.append("doid_to_mesh" if doid else "mesh_only")
        elif doid:
            concept_id.append(doid)
            concept_type.append("DOID")
            concept_name.append(str(row.final_name).strip())
            basis.append("doid_only")
        else:
            concept_id.append("LOCAL:" + str(row.normalized_name))
            concept_type.append("LOCAL")
            concept_name.append(str(row.raw_disease_name).strip())
            basis.append("local")
    mapping["concept_id"] = concept_id
    mapping["concept_type"] = concept_type
    mapping["concept_name"] = concept_name
    mapping["concept_basis"] = basis
    mapping["id_type"] = mapping["concept_type"]
    mapping["final_disease_id"] = mapping["concept_id"]
    mapping.loc[~doid_mask, "final_name"] = ""
    mapping.to_csv(ROOT / "data/interim/disease_mapping_v0.2.csv", index=False)

    # Cancer label table from the reviewed adjudication, with corrected DOIDs
    # (e.g. Mesothelioma -> malignant mesothelioma) applied from the mapping merge.
    cancer = pd.read_csv(ROOT / "data/curation/review_965/cancer_label_adjudication_reviewed.csv", dtype=str, keep_default_na=False)
    corrected = mapping.set_index("raw_disease_name")["final_doid"].to_dict()
    cancer["final_doid"] = cancer["raw_disease_name"].map(corrected).fillna(cancer["final_doid"])
    cancer["doid_cancer"] = cancer["final_doid"].map(
        lambda d: str(bool(d.startswith("DOID:") and (d == "DOID:162" or "DOID:162" in index.ancestors(d)))).lower()
    )
    cancer.to_csv(ROOT / "data/curation/cancer_label_v0.2.csv", index=False)

    total_records = int(pd.to_numeric(mapping["n_records_total"], errors="coerce").fillna(0).sum())
    doid_records = int(pd.to_numeric(mapping.loc[doid_mask, "n_records_total"], errors="coerce").fillna(0).sum())
    summary = {
        "review_rows": int(len(review)),
        "mapped": int((review["review_decision"] == "mapped").sum()),
        "ambiguous": int((review["review_decision"] == "ambiguous").sum()),
        "unmapped": int((review["review_decision"] == "unmapped").sum()),
        "mapping_rows": int(len(mapping)),
        "final_doid_rows": int(doid_mask.sum()),
        "doid_distinct_coverage": float(doid_mask.mean()),
        "doid_records": doid_records,
        "total_records": total_records,
        "doid_record_coverage": float(doid_records / max(total_records, 1)),
        "concept_type_counts": mapping["concept_type"].value_counts().to_dict(),
        "cancer_rows": int(len(cancer)),
        "cancer_label_counts": cancer["chosen_cancer_label"].value_counts().to_dict(),
        "unresolved_cancer": cancer.loc[cancer["chosen_cancer_label"] == "ambiguous", "raw_disease_name"].tolist(),
        "note": "v0.2 working merge; not split v1. Ambiguous rows have no final DOID.",
    }
    (ROOT / "data/processed/review_965_merge_report.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
