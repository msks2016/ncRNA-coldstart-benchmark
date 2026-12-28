#!/usr/bin/env python3
"""Freeze split v1.1 with hashes, union-of-positives, index, and manifest."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ncrna_bench.io import sha256_file, sha256_json


def hash_union(frame: pd.DataFrame, diseases: list[str]) -> dict:
    out = {}
    for disease in diseases:
        sub = frame[frame["disease_id"] == disease]
        pairs = sorted({(str(row.ncrna_type), str(row.ncrna_id)) for row in sub.itertuples()})
        out[disease] = sha256_json(pairs)
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--splits", default="splits/v1.1")
    parser.add_argument("--archive", action="store_true")
    args = parser.parse_args()
    split_root = ROOT / args.splits
    if not split_root.exists():
        raise SystemExit(f"missing {split_root}")

    mesh_pos = pd.read_csv(ROOT / "data/processed/v1.1/associations_mesh_v1.csv", dtype=str, keep_default_na=False)
    doid_pos = pd.read_csv(ROOT / "data/processed/v1.1/associations_doid_v1.csv", dtype=str, keep_default_na=False)
    union_dir = split_root / "UNION_OF_POSITIVES.json"
    union_all = {}
    split_rows = []
    split_manifest = []

    for split_dir in sorted(p for p in split_root.iterdir() if p.is_dir()):
        assignments = split_dir / "assignments.csv"
        audit = split_dir / "audit.json"
        manifest = split_dir / "manifest.json"
        if not all(p.exists() for p in [assignments, audit, manifest]):
            raise SystemExit(f"incomplete split: {split_dir}")
        audit_data = json.load(open(audit, encoding="utf-8"))
        if not audit_data.get("passed"):
            raise SystemExit(f"failed audit: {split_dir}")
        df = pd.read_csv(assignments, dtype=str, keep_default_na=False)
        counts = df["partition"].value_counts().to_dict()
        diseases = sorted(df.loc[df["partition"] == "test", "disease_id"].unique())
        source = doid_pos if split_dir.name.startswith("doid_") else mesh_pos
        union = hash_union(source, diseases)
        (split_dir / "union_of_positives.json").write_text(json.dumps(union, indent=2) + "\n", encoding="utf-8")
        union_hash = sha256_json(union)
        union_all[split_dir.name] = union_hash
        split_rows.append({
            "split": split_dir.name,
            "path": str(split_dir.relative_to(ROOT)),
            "train": counts.get("train", 0),
            "val": counts.get("val", 0),
            "test": counts.get("test", 0),
            "audit_passed": True,
            "assignment_sha256": sha256_file(str(assignments)),
            "audit_sha256": sha256_file(str(audit)),
            "manifest_sha256": sha256_file(str(manifest)),
            "union_of_positives_sha256": union_hash,
        })
        split_manifest.append({
            "name": split_dir.name,
            "assignments": str(assignments.relative_to(ROOT)),
            "assignment_sha256": sha256_file(str(assignments)),
            "audit_sha256": sha256_file(str(audit)),
            "manifest_sha256": sha256_file(str(manifest)),
            "union_of_positives_sha256": union_hash,
        })

    union_dir.write_text(json.dumps(union_all, indent=2) + "\n", encoding="utf-8")
    index_path = split_root / "SPLIT_INDEX_v1.1.csv"
    with index_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(split_rows[0]))
        writer.writeheader()
        writer.writerows(split_rows)

    frozen = {
        "version": "v1.1",
        "frozen_at": datetime.now(timezone.utc).isoformat(),
        "status": "frozen",
        "data_files": {
            "mapping": "data/interim/disease_mapping_v1.1.csv",
            "mapping_sha256": sha256_file(str(ROOT / "data/interim/disease_mapping_v1.1.csv")),
            "cancer_table": "data/curation/cancer_label_v1.1.csv",
            "cancer_table_sha256": sha256_file(str(ROOT / "data/curation/cancer_label_v1.1.csv")),
            "reconciliation": "data/curation/reconciliation_round2_final.csv",
            "reconciliation_sha256": sha256_file(str(ROOT / "data/curation/reconciliation_round2_final.csv")),
            "associations": "data/processed/v1.1/associations_v1.csv",
            "associations_sha256": sha256_file(str(ROOT / "data/processed/v1.1/associations_v1.csv")),
            "mesh_associations_sha256": sha256_file(str(ROOT / "data/processed/v1.1/associations_mesh_v1.csv")),
            "doid_associations_sha256": sha256_file(str(ROOT / "data/processed/v1.1/associations_doid_v1.csv")),
        },
        "splits": split_manifest,
        "split_index": str(index_path.relative_to(ROOT)),
        "union_of_positives": str(union_dir.relative_to(ROOT)),
        "note": "v1.1 frozen after full 2,723-string review and round-2 reconciliation. 330 ambiguous rows carry no DOID and are excluded from the DOID tier; they remain in the MeSH/local tiers.",
    }
    manifest_path = split_root / "MANIFEST.json"
    manifest_path.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"manifest": str(manifest_path), "index": str(index_path), "splits": len(split_rows)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
