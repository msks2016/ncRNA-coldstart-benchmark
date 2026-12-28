#!/usr/bin/env python3
"""Build entity metadata for a given association tier.

Examples:
    .venv/bin/python scripts/build_entities.py \
        --associations data/processed/associations_mesh_v1.csv \
        --out data/processed/entities_mesh_v1.csv
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.doid import DoidIndex


CANCER_PATTERN = re.compile(
    r"cancer|carcinoma|malignant|sarcoma|lymphoma|leuka?emia|melanoma|myeloma|glioma|glioblastoma|mesothelioma",
    re.I,
)
NEOPLASM_PATTERN = re.compile(
    r"neoplasm|tumou?r|cancer|carcinoma|sarcoma|lymphoma|leuka?emia|melanoma|myeloma|glioma|glioblastoma|adenoma|hamartoma",
    re.I,
)


def mir_family(ncrna_id: str) -> str:
    match = re.match(r"hsa-(mir-\d+[a-z]?|let-7[a-z]?)", str(ncrna_id).lower())
    return match.group(1) if match else ""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--associations", default="data/processed/associations_v0.csv")
    parser.add_argument("--out", default="data/processed/entities_v0.csv")
    parser.add_argument("--cancer-table", default=None)
    args = parser.parse_args()

    assoc = pd.read_csv(ROOT / args.associations, dtype=str, keep_default_na=False)
    index = DoidIndex.from_obo(str(ROOT / "data/raw/doid/doid.obo"))
    cancer_labels = {}
    if args.cancer_table:
        cancer = pd.read_csv(ROOT / args.cancer_table, dtype=str, keep_default_na=False)
        cancer_labels = {
            row.final_doid: row.chosen_cancer_label
            for row in cancer.itertuples()
            if str(row.final_doid).strip()
        }

    ncrna = (
        assoc.groupby(["ncrna_id", "ncrna_type"])
        .size()
        .reset_index(name="degree")
        .rename(columns={"ncrna_id": "entity_id"})
    )
    ncrna["entity_type"] = "ncrna"
    ncrna["disease_name"] = ""
    ncrna["family_id"] = ncrna.apply(
        lambda row: mir_family(row["entity_id"]) if row["ncrna_type"] == "miRNA" else "", axis=1
    )
    ncrna["cluster_id"] = ""
    ncrna["mesh_tree"] = ""
    ncrna["doid"] = ""
    ncrna["is_cancer"] = ""
    ncrna["is_neoplasm"] = ""
    ncrna["cancer_label"] = ""
    ncrna["doid_ancestors"] = ""

    disease_names = (
        assoc.groupby("disease_id")["disease_name"]
        .agg(lambda values: values.value_counts().index[0])
        .to_dict()
    )
    diseases = assoc.groupby("disease_id").size().reset_index(name="degree")
    diseases["entity_type"] = "disease"
    diseases["entity_id"] = diseases["disease_id"]
    diseases["disease_name"] = diseases["disease_id"].map(disease_names)
    diseases["family_id"] = ""
    diseases["cluster_id"] = ""

    def mesh_tree(value: str) -> str:
        subset = assoc.loc[assoc["disease_id"] == value, "mesh_tree"]
        return subset.iloc[0] if len(subset) else ""

    diseases["mesh_tree"] = diseases["disease_id"].map(mesh_tree)
    if "doid" in assoc.columns:
        doid_by_id = assoc.groupby("disease_id")["doid"].agg(lambda values: values.value_counts().index[0]).to_dict()
    else:
        doid_by_id = {}
    diseases["doid"] = diseases["disease_id"].map(doid_by_id).fillna("")
    diseases.loc[
        diseases["disease_id"].str.startswith("DOID:") & diseases["doid"].eq(""),
        "doid",
    ] = diseases["disease_id"]

    def is_descendant(doid: str, root: str) -> bool:
        return bool(doid.startswith("DOID:") and (doid == root or root in index.ancestors(doid)))

    def cancer_flag(row) -> str:
        doid = str(row["doid"]).strip()
        label = cancer_labels.get(doid, "")
        if label == "DOID_cancer":
            return "true"
        if label in {"not_cancer", "not_applicable"}:
            return "false"
        if doid:
            return str(is_descendant(doid, "DOID:162")).lower()
        return str(bool(CANCER_PATTERN.search(str(row["disease_name"])))).lower()

    def neoplasm_flag(row) -> str:
        doid = str(row["doid"]).strip()
        by_doid = is_descendant(doid, "DOID:14566")
        by_mesh = any(tree == "C04" or tree.startswith("C04.") for tree in str(row["mesh_tree"]).split(";") if tree)
        by_name = bool(NEOPLASM_PATTERN.search(str(row["disease_name"])))
        return str(by_doid or by_mesh or by_name).lower()

    diseases["cancer_label"] = diseases["doid"].map(cancer_labels).fillna("")
    diseases["is_cancer"] = diseases.apply(cancer_flag, axis=1)
    diseases["is_neoplasm"] = diseases.apply(neoplasm_flag, axis=1)
    diseases["doid_ancestors"] = diseases["disease_id"].map(
        lambda d: ";".join(sorted(index.ancestors(d))) if str(d).startswith("DOID:") else ""
    )
    diseases = diseases.drop(columns=["disease_id"])

    entities = pd.concat([ncrna, diseases], ignore_index=True, sort=False)
    columns = [
        "entity_type",
        "entity_id",
        "ncrna_type",
        "disease_name",
        "family_id",
        "cluster_id",
        "mesh_tree",
        "doid",
        "is_cancer",
        "is_neoplasm",
        "cancer_label",
        "doid_ancestors",
        "degree",
    ]
    for column in columns:
        if column not in entities:
            entities[column] = ""
    entities = entities[columns].sort_values(["entity_type", "entity_id"])
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    entities.to_csv(out, index=False)
    print(entities.groupby("entity_type").size().to_string())
    print("cancer diseases:", int((entities["is_cancer"] == "true").sum()))
    print("neoplasm diseases:", int((entities["is_neoplasm"] == "true").sum()))
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
