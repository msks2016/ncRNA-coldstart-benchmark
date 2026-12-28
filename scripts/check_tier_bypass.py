#!/usr/bin/env python3
"""Check ontology-tier bypass and cold validation disjointness on v1.0."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "splits/v1.0/TIER_BYPASS_CHECK.json"


def main() -> int:
    report = {}
    for path in sorted((ROOT / "splits/v1.0").glob("*/assignments.csv")):
        name = path.parent.name
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
        prefixes = df["disease_id"].str.split(":").str[0].value_counts().to_dict()
        expected = "DOID" if name.startswith("doid") else "MESH"
        bad = sorted(prefix for prefix in prefixes if prefix != expected)
        # test/val group overlap only for group-disjoint splits
        group_key = "disease_id" if name in {"disease_closure", "disease_heldout", "doid_disease_closure", "doid_disease_closure_strict", "doid_cancer_heldout"} else None
        overlap = 0
        if group_key:
            for _, group in df.groupby(["repeat", "fold"]):
                test = set(group.loc[group["partition"] == "test", group_key])
                val = set(group.loc[group["partition"] == "val", group_key])
                overlap += len(test & val)
        report[name] = {
            "expected_prefix": expected,
            "disease_id_prefixes": prefixes,
            "tier_bypass_prefixes": bad,
            "cold_test_val_group_overlap": overlap if group_key else None,
            "passed": not bad and (overlap == 0 if group_key else True),
        }
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if all(v["passed"] for v in report.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
