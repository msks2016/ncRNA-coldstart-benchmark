#!/usr/bin/env python3
"""Hash the v0.1 data, ontology, review, and split artifacts."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.io import sha256_file

FILES = [
    "data/raw/MANIFEST.json",
    "data/interim/disease_mapping_v0.csv",
    "data/interim/disease_mapping_summary.json",
    "data/interim/mesh_lookup.json",
    "data/interim/mesh_tree.json",
    "data/interim/records_long.csv",
    "data/processed/associations_v0.csv",
    "data/processed/associations_mesh_v1.csv",
    "data/processed/associations_doid_v1.csv",
    "data/processed/associations_local_v1.csv",
    "data/processed/associations_mesh_main_v1.csv",
    "data/processed/associations_doid_main_v1.csv",
    "data/processed/associations_doid_strict_v1.csv",
    "data/processed/associations_doid_strict_main_v1.csv",
    "data/processed/associations_hybrid_main_v1.csv",
    "data/processed/entities_mesh_main_v1.csv",
    "data/processed/entities_doid_main_v1.csv",
    "data/processed/entities_doid_strict_main_v1.csv",
    "data/processed/entities_v0.csv",
    "data/processed/harmonization_report.json",
    "data/curation/review_plan.csv",
    "data/curation/review_sample_200.csv",
    "data/curation/review_priority_95.csv",
    "data/curation/curator1_review.csv",
    "data/curation/curator2_review.csv",
    "data/curation/ambiguous_tiebreak.csv",
    "data/curation/specificity_review.csv",
    "data/curation/cancer_label_adjudication.csv",
    "data/curation/manual_overrides.csv",
    "data/processed/mesh_doid_cancer_concordance.csv",
    "data/processed/mesh_doid_cancer_concordance.json",
    "data/processed/tier_a_exclusions.csv",
    "data/processed/tier_a_excluded_diseases.csv",
    "data/processed/cold_training_disease_summary.csv",
    "data/processed/pair_dedup_report.json",
    "data/processed/canary_popularity.json",
    "data/processed/SPLIT_INDEX_v0.1.csv",
]

RELEASES = {
    "hmdd": "v4.0",
    "lncrnadisease": "v3.0",
    "circr2disease": "v2.0",
    "doid": "releases/2026-10-29",
    "mesh": "NLM MeSH 2026 descriptor JSON (accessed 2026-11-07)",
    "python": "3.9.6",
    "pandas": "2.1.4",
}


def main() -> int:
    entries = []
    for rel in FILES:
        path = ROOT / rel
        if path.exists():
            entries.append({"path": rel, "bytes": path.stat().st_size, "sha256": sha256_file(str(path))})
    split_entries = []
    for directory in ["splits/exploratory", "splits/main_mesh", "splits/sensitivity_doid", "splits/controls", "splits/negative_control"]:
        for split in sorted((ROOT / directory).glob("*/manifest.json")):
            split_entries.append(
                {
                    "split": f"{Path(directory).name}/{split.parent.name}",
                    "manifest_sha256": sha256_file(str(split)),
                    "assignments_sha256": sha256_file(str(split.parent / "assignments.csv")),
                    "audit_sha256": sha256_file(str(split.parent / "audit.json")),
                }
            )
    manifest = {
        "version": "v0.1-exploratory",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "releases": RELEASES,
        "note": "Exploratory, not the final frozen benchmark release.",
        "files": entries,
        "splits": split_entries,
    }
    path = ROOT / "data/processed/MANIFEST_v0.json"
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"manifest": str(path), "files": len(entries), "splits": len(split_entries)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
