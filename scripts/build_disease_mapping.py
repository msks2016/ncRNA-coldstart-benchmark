#!/usr/bin/env python3
"""Build a DOID candidate table for every distinct source disease string.

Run with the project venv:

    PYTHONPATH=src .venv/bin/python scripts/build_disease_mapping.py

Outputs:
    data/interim/disease_mapping_candidates.csv
    data/interim/disease_mapping_v0.csv
    data/interim/disease_mapping_summary.json
"""

from __future__ import annotations

import json
import os
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.doid import DoidIndex, load_mondo_mesh_crosswalk


def source_name_frames() -> pd.DataFrame:
    frames = []
    hm = pd.read_csv(ROOT / "data/raw/hmdd_v4/alldata_v4.txt", sep="\t", dtype=str, keep_default_na=False)
    hm = hm[hm["miRNA"].str.strip().str.lower().str.startswith("hsa-")]
    frames.append(pd.DataFrame({"source": "HMDD", "raw_disease_name": hm["disease"].str.strip()}))
    lnc = pd.read_csv(ROOT / "data/raw/lncrnadisease_v3/website_alldata.tsv", sep="\t", dtype=str, keep_default_na=False)
    lnc = lnc[
        lnc["Species"].str.strip().str.lower().eq("homo sapiens")
        & lnc["ncRNA Category"].str.strip().str.lower().eq("lncrna")
    ]
    frames.append(pd.DataFrame({"source": "LncRNADisease", "raw_disease_name": lnc["Disease Name"].str.strip()}))
    circ = pd.read_excel(ROOT / "data/raw/circr2disease_v2/circRNA-disease_entries.xlsx", dtype=str, keep_default_na=False)
    circ = circ[circ["Species"].str.strip().str.lower().isin({"human", "homo sapiens"})]
    frames.append(pd.DataFrame({"source": "CircR2Disease", "raw_disease_name": circ["Disease Name"].str.strip()}))
    df = pd.concat(frames, ignore_index=True)
    df = df[df["raw_disease_name"].ne("")]
    return df


def mesh_for(label: str, lookup: dict) -> tuple[str, str]:
    values = lookup.get(label, [])
    if isinstance(values, dict):
        return "", ""
    if not values:
        return "", ""
    # Prefer an exact case-insensitive label match.
    for item in values:
        if str(item.get("label", "")).strip().lower() == label.strip().lower():
            resource = str(item.get("resource", ""))
            return resource.rsplit("/", 1)[-1], str(item.get("label", ""))
    item = values[0]
    resource = str(item.get("resource", ""))
    return resource.rsplit("/", 1)[-1], str(item.get("label", ""))


def main() -> int:
    freq = source_name_frames()
    counts = freq.groupby(["source", "raw_disease_name"]).size().reset_index(name="n_records")
    total = freq.groupby("raw_disease_name").size().reset_index(name="n_records_total")
    lookup = json.load(open(ROOT / "data/interim/mesh_lookup.json", encoding="utf-8"))
    index = DoidIndex.from_obo(str(ROOT / "data/raw/doid/doid.obo"))
    mondo_path = ROOT / "data/raw/mondo/mondo-edit.obo"
    if mondo_path.exists():
        index.add_mondo_crosswalk(load_mondo_mesh_crosswalk(str(mondo_path)))

    rows = []
    for _, row in total.iterrows():
        name = row["raw_disease_name"]
        mesh_id, mesh_label = mesh_for(name, lookup)
        candidate = index.candidate_row(name, mesh_id or None, mesh_label or None)
        candidate["n_records_total"] = int(row["n_records_total"])
        rows.append(candidate)
    candidates = pd.DataFrame(rows)

    # Attach per-source frequencies.
    for source in ["HMDD", "LncRNADisease", "CircR2Disease"]:
        sub = counts[counts["source"] == source][["raw_disease_name", "n_records"]].rename(
            columns={"n_records": f"n_{source}"}
        )
        candidates = candidates.merge(sub, on="raw_disease_name", how="left")
        candidates[f"n_{source}"] = candidates[f"n_{source}"].fillna(0).astype(int)

    overrides_path = ROOT / "data/curation/manual_overrides.csv"
    candidates["mapping_relation"] = candidates["match_method"].map(
        lambda method: "exact" if method == "exact" else "synonym"
    )
    if overrides_path.exists():
        overrides = pd.read_csv(overrides_path, dtype=str).fillna("")
        if "mapping_relation" not in overrides.columns:
            overrides["mapping_relation"] = "exact"
        overrides = overrides[
            ["raw_disease_name", "final_doid", "mapping_relation", "reason"]
        ].drop_duplicates("raw_disease_name")
        candidates = candidates.merge(overrides, on="raw_disease_name", how="left", suffixes=("", "_override"))
        mask = candidates["final_doid_override"].fillna("").astype(str).str.strip().ne("")
        candidates.loc[mask, "final_doid"] = candidates.loc[mask, "final_doid_override"]
        candidates.loc[mask, "final_name"] = candidates.loc[mask, "final_doid"].map(index.name)
        candidates.loc[mask, "mapping_relation"] = candidates.loc[mask, "mapping_relation_override"].replace("", "exact")
        candidates.loc[mask, "match_method"] = "manual_override"
        candidates.loc[mask, "confidence"] = 0.9
        candidates.loc[mask, "review_status"] = "manual"
        candidates.loc[mask, "notes"] = candidates.loc[mask, "reason"]
        candidates = candidates.drop(columns=["final_doid_override", "mapping_relation_override", "reason"])

    # Unify the same disease across sources before any split. A DOID with a
    # MeSH cross-reference gets one canonical MeSH concept; this is what makes
    # "Stomach Neoplasms" and "Gastric cancer" the same node.
    doid_mask = candidates["final_doid"].astype(str).str.strip().ne("")
    mesh_id = candidates["mesh_id"].astype(str).str.strip()
    mesh_label = candidates["mesh_label"].astype(str).str.strip()
    mesh_label_by_id = {
        row.mesh_id: row.mesh_label
        for row in candidates[candidates["mesh_id"].astype(str).str.strip().ne("")].itertuples()
        if str(row.mesh_id).strip()
    }

    cross = candidates[doid_mask & mesh_id.ne("")][["final_doid", "mesh_id", "n_records_total"]].copy()
    canonical_mesh: Dict[str, str] = {}
    mesh_alternatives: Dict[str, List[str]] = {}
    for doid, group in cross.groupby("final_doid"):
        scores = group.groupby("mesh_id")["n_records_total"].sum().sort_values(ascending=False)
        canonical_mesh[doid] = str(scores.index[0])
        mesh_alternatives[doid] = list(scores.index)

    canonical_mesh_id = []
    canonical_mesh_label = []
    concept_id = []
    concept_type = []
    concept_name = []
    concept_basis = []
    for row in candidates.itertuples():
        doid = str(row.final_doid).strip()
        row_mesh = str(row.mesh_id).strip()
        if doid and doid in canonical_mesh:
            chosen_mesh = canonical_mesh[doid]
            basis = "doid_to_mesh"
        elif doid:
            chosen_mesh = row_mesh
            basis = "doid_only" if not row_mesh else "doid_to_mesh"
        elif row_mesh:
            chosen_mesh = row_mesh
            basis = "mesh_only"
        else:
            chosen_mesh = ""
            basis = "local"
        if chosen_mesh:
            cid = "MESH:" + chosen_mesh
            ctype = "MESH"
            cname = mesh_label_by_id.get(chosen_mesh, str(row.mesh_label).strip())
        elif doid:
            cid = doid
            ctype = "DOID"
            cname = str(row.final_name).strip()
        else:
            cid = "LOCAL:" + str(row.normalized_name)
            ctype = "LOCAL"
            cname = str(row.raw_disease_name).strip()
        canonical_mesh_id.append(chosen_mesh)
        canonical_mesh_label.append(mesh_label_by_id.get(chosen_mesh, ""))
        concept_id.append(cid)
        concept_type.append(ctype)
        concept_name.append(cname)
        concept_basis.append(basis)

    candidates["mesh_id_canonical"] = canonical_mesh_id
    candidates["mesh_label_canonical"] = canonical_mesh_label
    candidates["concept_id"] = concept_id
    candidates["concept_type"] = concept_type
    candidates["concept_name"] = concept_name
    candidates["concept_basis"] = concept_basis
    candidates["final_disease_id"] = candidates["concept_id"]
    candidates["id_type"] = candidates["concept_type"]
    candidates.loc[~doid_mask, "mapping_relation"] = ""
    candidates.loc[doid_mask & candidates["mapping_relation"].eq(""), "mapping_relation"] = "synonym"
    # final_name is only for an accepted DOID; never fill it from a suggestion.
    candidates.loc[~doid_mask, "final_name"] = ""

    candidates = candidates.sort_values(["n_records_total", "raw_disease_name"], ascending=[False, True])
    outdir = ROOT / "data/interim"
    os.makedirs(outdir, exist_ok=True)
    candidates.to_csv(outdir / "disease_mapping_candidates.csv", index=False)
    candidates.to_csv(outdir / "disease_mapping_v0.csv", index=False)

    total_records = int(freq.shape[0])
    mapped = candidates["final_doid"].astype(str).str.strip().ne("")
    any_id = candidates["final_disease_id"].astype(str).str.strip().ne("")
    summary = {
        "distinct_strings": int(len(candidates)),
        "total_records": total_records,
        "doid_distinct": int(mapped.sum()),
        "doid_records": int(candidates.loc[mapped, "n_records_total"].sum()),
        "doid_distinct_coverage": float(mapped.mean()),
        "doid_record_coverage": float(candidates.loc[mapped, "n_records_total"].sum() / max(total_records, 1)),
        "any_id_distinct": int(any_id.sum()),
        "any_id_records": int(candidates.loc[any_id, "n_records_total"].sum()),
        "any_id_distinct_coverage": float(any_id.mean()),
        "any_id_record_coverage": float(candidates.loc[any_id, "n_records_total"].sum() / max(total_records, 1)),
        "id_type_counts": dict(Counter(candidates["id_type"])),
        "review_distinct": int((candidates["review_status"] == "review").sum()),
        "auto_distinct": int((candidates["review_status"] == "auto").sum()),
        "method_counts": dict(Counter(candidates["match_method"])),
        "top_unmapped": candidates.loc[~mapped, ["raw_disease_name", "n_records_total", "mesh_id", "fuzzy_name", "fuzzy_score", "final_disease_id"]]
        .head(30)
        .to_dict(orient="records"),
    }
    with open(outdir / "disease_mapping_summary.json", "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
