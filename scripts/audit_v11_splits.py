#!/usr/bin/env python3
"""Audit v1.1 10-repeat splits one repeat at a time to bound memory."""

from __future__ import annotations

import csv
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.audit import audit_assignments
from ncrna_bench.io import read_csv

CONFIG = {
    "disease_closure": ("disease_closure_heldout", "data/processed/v1.1/entities_mesh_main_v1.csv", {"ontology": "mesh"}),
    "disease_heldout": ("disease_heldout", "data/processed/v1.1/entities_mesh_main_v1.csv", {}),
    "degree_matched": ("degree_matched", "data/processed/v1.1/entities_mesh_main_v1.csv", {"entity_type": "ncrna"}),
    "random": ("random", "data/processed/v1.1/entities_mesh_main_v1.csv", {}),
    "family_miRNA": ("family_heldout", "data/processed/v1.1/entities_mesh_miRNA_main_v1.csv", {}),
    "temporal_2019": ("temporal", "data/processed/v1.1/entities_mesh_main_v1.csv", {"cutoff": 2019, "gap": 1}),
    "temporal_2020": ("temporal", "data/processed/v1.1/entities_mesh_main_v1.csv", {"cutoff": 2020, "gap": 1}),
    "temporal_2021": ("temporal", "data/processed/v1.1/entities_mesh_main_v1.csv", {"cutoff": 2021, "gap": 1}),
    "doid_disease_closure": ("disease_closure_heldout", "data/processed/v1.1/entities_doid_main_v1.csv", {"ontology": "doid"}),
    "doid_disease_closure_strict": ("disease_closure_heldout", "data/processed/v1.1/entities_doid_strict_main_v1.csv", {"ontology": "doid"}),
    "doid_cancer_heldout": ("cancer_heldout", "data/processed/v1.1/entities_doid_main_v1.csv", {}),
}


def split_by_repeat(assignments: Path, tmp: Path) -> dict[int, Path]:
    tmp.mkdir(parents=True, exist_ok=True)
    handles, writers, paths = {}, {}, {}
    with assignments.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        header = reader.fieldnames or []
        for row in reader:
            repeat = int(row.get("repeat", 0))
            if repeat not in writers:
                path = tmp / f"repeat_{repeat}.csv"
                handles[repeat] = path.open("w", encoding="utf-8", newline="")
                writers[repeat] = csv.DictWriter(handles[repeat], fieldnames=header)
                writers[repeat].writeheader()
                paths[repeat] = path
            writers[repeat].writerow(row)
    for handle in handles.values():
        handle.close()
    return paths


def main() -> int:
    split_root = ROOT / "splits/v1.1"
    failures = []
    for name, (strategy, entities_path, kwargs) in CONFIG.items():
        split_dir = split_root / name
        if not (split_dir / "assignments.csv").exists():
            failures.append({"split": name, "error": "missing assignments"})
            continue
        tmp = split_root / f".audit_tmp_{name}"
        if tmp.exists():
            shutil.rmtree(tmp)
        paths = split_by_repeat(split_dir / "assignments.csv", tmp)
        reports = []
        for repeat, path in sorted(paths.items()):
            rows = read_csv(str(path))
            report = audit_assignments(
                rows,
                strategy,
                entities=read_csv(str(ROOT / entities_path)),
                ontology=kwargs.get("ontology", "mesh"),
                entity_type=kwargs.get("entity_type", "ncrna"),
                cutoff=kwargs.get("cutoff"),
                gap=kwargs.get("gap", 2),
                min_test_positives=1,
                min_test_diseases=10,
            )
            reports.append({"repeat": repeat, "passed": report["passed"], "checks": report["checks"]})
        shutil.rmtree(tmp)
        passed = all(item["passed"] for item in reports)
        out = {
            "strategy": strategy,
            "repeat_reports": reports,
            "passed": passed,
            "checks": [{"id": f"repeat_{item['repeat']}", "status": "pass" if item["passed"] else "fail", "details": ""} for item in reports],
        }
        (split_dir / "audit.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
        print(name, "repeats", len(reports), "passed", passed)
        if not passed:
            failures.append({"split": name, "error": "audit failed"})
    print(json.dumps({"failures": failures}, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
