#!/usr/bin/env python3
"""Build Supplementary Tables S1-S4 from frozen audit/hash files."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "manuscript/supplementary"
OUT.mkdir(parents=True, exist_ok=True)

# S1 - split audits
idx = pd.read_csv(ROOT / "splits/v1.1/SPLIT_INDEX_v1.1.csv")
idx = idx.rename(columns={"train": "train_edges", "val": "val_edges", "test": "test_edges"})
idx[["split", "path", "train_edges", "val_edges", "test_edges", "audit_passed",
     "assignment_sha256", "audit_sha256", "manifest_sha256", "union_of_positives_sha256"]].to_csv(
    OUT / "Table_S1_split_audits.csv", index=False)

# S2 - tier bypass
tier = json.load(open(ROOT / "splits/v1.1/TIER_BYPASS_CHECK.json"))
rows = []
for split, rec in tier.items():
    prefixes = rec.get("disease_id_prefixes", {})
    rows.append({
        "split": split,
        "expected_prefix": rec.get("expected_prefix"),
        "disease_id_prefixes": "; ".join(f"{k}:{v}" for k, v in prefixes.items()),
        "tier_bypass_prefixes": "; ".join(rec.get("tier_bypass_prefixes", [])) or "none",
        "cold_test_val_group_overlap": rec.get("cold_test_val_group_overlap"),
        "passed": rec.get("passed"),
    })
pd.DataFrame(rows).to_csv(OUT / "Table_S2_tier_bypass.csv", index=False)

# S3 - human review agreement
kappa = json.load(open(ROOT / "data/processed/second_reviewer_kappa_v0.json"))
completion = {
    "precision_99": 99, "mapped_757_sample": 76, "unmapped_208_sample": 21,
    "tail_919_sample": 92, "auto_839_sample": 84, "cancer_55": 55, "blockers_16": 16,
}
rows = []
for task, rec in kappa.items():
    n = rec.get("n")
    both = rec.get("both_mapped")
    exact = rec.get("exact_doid_agreement") if both and both > 0 else None
    binary = rec.get("kappa_binary_mapped", rec.get("kappa_binary_cancer"))
    category = rec.get("kappa_category", rec.get("kappa"))
    rows.append({
        "task": task,
        "completed_rows": completion.get(task),
        "n": n,
        "both_mapped": both,
        "exact_doid_agreement": exact,
        "binary_kappa": binary,
        "category_kappa": category,
        "agreement_endpoint": "cancer label" if task == "cancer_55" else "mapped vs not mapped",
        "note": "exact DOID not defined" if exact is None else "",
    })
s3 = pd.DataFrame(rows)
s3.to_csv(OUT / "Table_S3_human_review_agreement.csv", index=False)

# S4 - raw input hashes
manifest = json.load(open(ROOT / "data/raw/MANIFEST.json"))
verification = json.load(open(ROOT / "data/processed/RAW_INPUT_VERIFICATION.json"))
verified = {f["path"]: f for f in verification["files"]}
rows = []
for f in manifest["files"]:
    v = verified.get(f["path"], {})
    rows.append({
        "source": f.get("name"),
        "path": f.get("path"),
        "bytes": f.get("bytes"),
        "sha256": f.get("sha256"),
        "verified": v.get("status", "not_checked"),
        "url": f.get("url"),
        "license_note": f.get("license_note"),
    })
pd.DataFrame(rows).to_csv(OUT / "Table_S4_raw_input_hashes.csv", index=False)

print("wrote", sorted(p.name for p in OUT.glob("Table_S*.csv")))
