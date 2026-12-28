#!/usr/bin/env python3
"""Inject a deliberate entity leak and verify that the audit fails."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.audit import audit_assignments
from ncrna_bench.io import read_csv, write_csv


def main() -> int:
    source = ROOT / "splits/exploratory/disease_heldout"
    outdir = ROOT / "splits/negative_control"
    if not source.exists():
        raise SystemExit("Run scripts/run_exploratory_splits.sh first")
    outdir.mkdir(parents=True, exist_ok=True)
    rows = read_csv(str(source / "assignments.csv"))
    test_row = next(row for row in rows if row["partition"] == "test")
    leaked = dict(test_row)
    leaked["ncrna_id"] = "LEAK_CONTROL_NCRNA"
    leaked["partition"] = "train"
    rows.append(leaked)
    write_csv(str(outdir / "assignments.csv"), rows)
    report = audit_assignments(
        rows,
        "disease_heldout",
        entities=read_csv(str(ROOT / "data/processed/entities_v0.csv")),
        min_test_positives=1,
        min_test_diseases=10,
    )
    (outdir / "audit.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    failures = [check for check in report["checks"] if check["status"] == "fail"]
    print(json.dumps({"passed": report["passed"], "failures": failures[:5]}, indent=2))
    if report["passed"] or not failures:
        print("ERROR: audit did not detect the deliberate leak", file=sys.stderr)
        return 1
    print("OK: audit detected the deliberate entity leak")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
