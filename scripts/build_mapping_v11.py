#!/usr/bin/env python3
"""Build the v1.1 disease mapping from the completed human review sheets.

Inputs
  data/interim/disease_mapping_v0.csv              (metadata, 2,723 strings)
  data/curation/human_review_return/reviewer_A/    (mapped_757, unmapped_208,
                                                    tail_919, auto_839)
  data/curation/reconciliation_round2_final.csv    (72 adjudications)

Outputs
  data/interim/disease_mapping_v1.1.csv
  data/curation/cancer_label_v1.1.csv
  data/processed/mapping_v1.1_summary.json
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.doid import DoidIndex

A = ROOT / "data/curation/human_review_return/reviewer_A"
B = ROOT / "data/curation/second_reviewer"
ALLOWED_REL = {"exact", "synonym", "broader", "narrower"}


def decision_map() -> dict:
    out = {}
    for f in ["mapped_757.csv", "unmapped_208.csv", "tail_919.csv", "auto_839.csv"]:
        d = pd.read_csv(A / f, dtype=str, keep_default_na=False)
        for r in d.itertuples():
            if r.raw_disease_name in out:
                raise ValueError(f"duplicate review row: {r.raw_disease_name}")
            out[r.raw_disease_name] = {
                "decision": r.human_decision.strip().lower(),
                "doid": r.human_doid.strip().upper(),
                "relation": r.human_relation.strip().lower(),
                "notes": r.human_notes.strip(),
                "sheet": f,
            }
    return out


def b_map() -> dict:
    out = {}
    for p in sorted(B.glob("*.csv")):
        d = pd.read_csv(p, dtype=str, keep_default_na=False)
        if "human_doid" not in d.columns:
            continue
        for r in d.itertuples():
            out.setdefault(r.raw_disease_name, {
                "decision": getattr(r, "human_decision", "").strip().lower(),
                "doid": r.human_doid.strip().upper(),
                "relation": getattr(r, "human_relation", "").strip().lower(),
            })
    return out


def main() -> int:
    index = DoidIndex.from_obo(str(ROOT / "data/raw/doid/doid.obo"))
    mapping = pd.read_csv(ROOT / "data/interim/disease_mapping_v0.csv", dtype=str, keep_default_na=False)
    dec = decision_map()
    b = b_map()

    fin = pd.read_csv(ROOT / "data/curation/reconciliation_round2_final.csv", dtype=str, keep_default_na=False)
    overrides = {}
    for r in fin.itertuples():
        if r.task == "cancer_55":
            continue
        overrides[r.raw_disease_name] = {
            "decision": r.final_decision.strip().lower(),
            "doid": r.final_doid.strip().upper(),
            "notes": r.notes.strip(),
            "task": r.task,
        }

    def relation_for(name: str, doid: str) -> str:
        a = dec[name]
        if a["decision"] == "mapped" and a["doid"] == doid and a["relation"] in ALLOWED_REL:
            return a["relation"]
        bb = b.get(name)
        if bb and bb["doid"] == doid and bb["relation"] in ALLOWED_REL:
            return bb["relation"]
        return "exact"

    status_notes = []
    for i, row in mapping.iterrows():
        name = row["raw_disease_name"]
        if name not in dec:
            raise KeyError(f"no review decision for {name!r}")
        d = dict(dec[name])
        if name in overrides:
            o = overrides[name]
            d["decision"] = o["decision"]
            d["doid"] = o["doid"]
            if o["notes"]:
                d["notes"] = f"[round2 final: {o['task']}] {o['notes']}"
            d["relation"] = relation_for(name, o["doid"]) if o["decision"] == "mapped" else ""
        if d["decision"] == "mapped":
            if not d["doid"].startswith("DOID:"):
                raise ValueError(f"{name}: mapped without DOID")
            try:
                index.name(d["doid"])
            except Exception as exc:  # noqa: BLE001
                raise ValueError(f"{name}: invalid DOID {d['doid']}") from exc
            rel = d["relation"] if d["relation"] in ALLOWED_REL else "exact"
            mapping.at[i, "final_doid"] = d["doid"]
            mapping.at[i, "final_name"] = index.name(d["doid"])
            mapping.at[i, "mapping_relation"] = rel
            mapping.at[i, "review_status"] = "reviewed_mapped"
        elif d["decision"] == "unmapped":
            mapping.at[i, "final_doid"] = ""
            mapping.at[i, "final_name"] = ""
            mapping.at[i, "mapping_relation"] = ""
            mapping.at[i, "review_status"] = "reviewed_unmapped"
        elif d["decision"] == "ambiguous":
            mapping.at[i, "final_doid"] = ""
            mapping.at[i, "final_name"] = ""
            mapping.at[i, "mapping_relation"] = ""
            mapping.at[i, "review_status"] = "ambiguous"
        else:
            raise ValueError(f"{name}: bad decision {d['decision']!r}")
        mapping.at[i, "match_method"] = "human_review_v1.1"
        mapping.at[i, "notes"] = d["notes"]
        status_notes.append(d["decision"])

    # ---- concept assignment (same logic as v1.0) --------------------------
    doid_mask = mapping["final_doid"].astype(str).str.strip().ne("")
    mesh_id = mapping["mesh_id"].astype(str).str.strip()
    cross = mapping[doid_mask & mesh_id.ne("")][["final_doid", "mesh_id", "n_records_total"]].copy()
    cross["n_records_total"] = pd.to_numeric(cross["n_records_total"], errors="coerce").fillna(0).astype(int)
    canonical = {}
    for doid, group in cross.groupby("final_doid"):
        canonical[doid] = str(group.groupby("mesh_id")["n_records_total"].sum().sort_values(ascending=False).index[0])
    mesh_label = {
        r.mesh_id: r.mesh_label
        for r in mapping[mapping["mesh_id"].astype(str).str.strip().ne("")].itertuples()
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
    mapping.to_csv(ROOT / "data/interim/disease_mapping_v1.1.csv", index=False)

    # ---- cancer labels ----------------------------------------------------
    cancer = pd.read_csv(ROOT / "data/curation/cancer_label_v1.0.csv", dtype=str, keep_default_na=False)
    final_by_name = mapping.set_index("raw_disease_name")["final_doid"].to_dict()
    cancer["final_doid"] = cancer["raw_disease_name"].map(final_by_name).fillna("")
    relabel = {r.raw_disease_name: r.final_cancer_label.strip()
               for r in fin.itertuples() if r.task == "cancer_55" and r.final_cancer_label.strip()}
    cancer["chosen_cancer_label"] = cancer.apply(
        lambda r: relabel.get(r.raw_disease_name, r.chosen_cancer_label), axis=1)
    # Normalise the legacy vocabulary and apply the v1.1 primary endpoint:
    # MDS/MPN are excluded from the primary cancer class.
    cancer["chosen_cancer_label"] = cancer["chosen_cancer_label"].replace({"DOID_cancer": "cancer"})
    mpn = {"Primary Myelofibrosis", "Thrombocythemia, Essential",
           "Myelodysplastic Syndromes", "Myeloproliferative Disorders"}
    mask = cancer["raw_disease_name"].isin(mpn)
    cancer.loc[mask, "chosen_cancer_label"] = "not_cancer"
    cancer.loc[mask, "review_notes"] = (
        cancer.loc[mask, "review_notes"].astype(str)
        + " [v1.1 primary endpoint: MDS/MPN excluded from cancer; doid_cancer=true retained as strict-DOID sensitivity]")
    cancer["doid_cancer"] = cancer["final_doid"].map(
        lambda d: str(bool(d.startswith("DOID:") and (d == "DOID:162" or "DOID:162" in index.ancestors(d)))).lower())
    cancer.to_csv(ROOT / "data/curation/cancer_label_v1.1.csv", index=False)

    # ---- summary ----------------------------------------------------------
    total_records = int(pd.to_numeric(mapping["n_records_total"], errors="coerce").fillna(0).sum())
    doid_records = int(pd.to_numeric(mapping.loc[doid_mask, "n_records_total"], errors="coerce").fillna(0).sum())
    summary = {
        "mapping_rows": int(len(mapping)),
        "decision_counts": dict(Counter(status_notes)),
        "final_doid_rows": int(doid_mask.sum()),
        "doid_distinct_coverage": float(doid_mask.mean()),
        "doid_records": doid_records,
        "total_records": total_records,
        "doid_record_coverage": float(doid_records / max(total_records, 1)),
        "relation_counts": mapping.loc[doid_mask, "mapping_relation"].value_counts().to_dict(),
        "review_status_counts": mapping["review_status"].value_counts().to_dict(),
        "concept_type_counts": mapping["concept_type"].value_counts().to_dict(),
        "reconciliation_overrides": int(len(overrides)),
        "cancer_label_counts": cancer["chosen_cancer_label"].value_counts().to_dict(),
        "cancer_rows": int(len(cancer)),
    }
    out = ROOT / "data/processed/mapping_v1.1_summary.json"
    out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
