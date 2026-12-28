#!/usr/bin/env python3
"""Apply the 17 blocker decisions to create v1.0 mapping and cancer tables."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.doid import DoidIndex


def main() -> int:
    mapping = pd.read_csv(ROOT / "data/interim/disease_mapping_v0.2.csv", dtype=str, keep_default_na=False)
    decisions = json.load(open(ROOT / "data/curation/v1_blockers_decisions.json", encoding="utf-8"))["rows"]
    index = DoidIndex.from_obo(str(ROOT / "data/raw/doid/doid.obo"))

    applied = 0
    for decision in decisions:
        name = decision["raw_disease_name"]
        if name not in set(mapping["raw_disease_name"]):
            raise ValueError(f"Unknown blocker: {name}")
        idx = mapping.index[mapping["raw_disease_name"] == name][0]
        final = decision["final_decision"].strip().lower()
        doid = decision["final_doid"].strip().upper()
        relation = decision["relation"].strip().lower()
        if final in {"mapped", "keep_mapping"}:
            if not doid:
                raise ValueError(f"{name}: mapped without DOID")
            mapping.at[idx, "final_doid"] = doid
            mapping.at[idx, "final_name"] = index.name(doid)
            mapping.at[idx, "mapping_relation"] = relation or "exact"
            mapping.at[idx, "match_method"] = "blocker_review"
            mapping.at[idx, "review_status"] = "reviewed_keep" if final == "keep_mapping" else "reviewed_mapped"
        elif final in {"unmapped", "ambiguous"}:
            mapping.at[idx, "final_doid"] = ""
            mapping.at[idx, "final_name"] = ""
            mapping.at[idx, "mapping_relation"] = ""
            mapping.at[idx, "review_status"] = "reviewed_unmapped" if final == "unmapped" else "ambiguous"
        else:
            raise ValueError(f"{name}: invalid decision {final}")
        mapping.at[idx, "notes"] = decision.get("notes", "")
        applied += 1

    doid_mask = mapping["final_doid"].astype(str).str.strip().ne("")
    if mapping["review_status"].eq("ambiguous").any():
        raise ValueError("Ambiguous rows remain after blocker decisions")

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
    mapping.to_csv(ROOT / "data/interim/disease_mapping_v1.0.csv", index=False)

    cancer = pd.read_csv(ROOT / "data/curation/cancer_label_v0.2.csv", dtype=str, keep_default_na=False)
    label_by_name = {d["raw_disease_name"]: d["final_cancer_label"].strip() for d in decisions if d.get("final_cancer_label", "").strip()}
    cancer["chosen_cancer_label"] = cancer.apply(
        lambda row: label_by_name.get(row["raw_disease_name"], row["chosen_cancer_label"]), axis=1
    )
    final_doid_by_name = mapping.set_index("raw_disease_name")["final_doid"].to_dict()
    cancer["final_doid"] = cancer["raw_disease_name"].map(final_doid_by_name).fillna("")
    cancer["doid_cancer"] = cancer["final_doid"].map(
        lambda d: str(bool(d.startswith("DOID:") and (d == "DOID:162" or "DOID:162" in index.ancestors(d)))).lower()
    )
    cancer.to_csv(ROOT / "data/curation/cancer_label_v1.0.csv", index=False)

    total_records = int(pd.to_numeric(mapping["n_records_total"], errors="coerce").fillna(0).sum())
    doid_records = int(pd.to_numeric(mapping.loc[doid_mask, "n_records_total"], errors="coerce").fillna(0).sum())
    summary = {
        "blockers_applied": applied,
        "mapping_rows": int(len(mapping)),
        "final_doid_rows": int(doid_mask.sum()),
        "doid_distinct_coverage": float(doid_mask.mean()),
        "doid_records": doid_records,
        "total_records": total_records,
        "doid_record_coverage": float(doid_records / max(total_records, 1)),
        "concept_type_counts": mapping["concept_type"].value_counts().to_dict(),
        "review_status_counts": mapping["review_status"].value_counts().to_dict(),
        "cancer_label_counts": cancer["chosen_cancer_label"].value_counts().to_dict(),
    }
    (ROOT / "data/processed/v1_blocker_application_report.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
