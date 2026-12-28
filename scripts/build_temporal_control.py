#!/usr/bin/env python3
"""Create a size-matched random control for the temporal split.

The temporal split has a large test set and a smaller training set. This control
uses the same train/validation/test sizes but samples pairs at random, so a
performance drop cannot be attributed to training size alone.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.io import write_csv


def main() -> int:
    assoc = pd.read_csv(ROOT / "data/processed/associations_mesh_main_v1.csv", dtype=str, keep_default_na=False)
    temporal_manifest = json.load(open(ROOT / "splits/main_mesh/temporal_2020/manifest.json"))
    counts = temporal_manifest["partition_counts"]
    n_train, n_val, n_test = counts["train"], counts["val"], counts["test"]
    total = n_train + n_val + n_test
    sample = assoc.sample(frac=1.0, random_state=20261107).head(total).copy()
    partitions = ["train"] * n_train + ["val"] * n_val + ["test"] * n_test
    sample["partition"] = partitions[: len(sample)]
    sample["split_id"] = "temporal_size_matched_random"
    sample["repeat"] = 0
    sample["fold"] = 0
    outdir = ROOT / "splits/controls/temporal_size_matched_random"
    outdir.mkdir(parents=True, exist_ok=True)
    write_csv(str(outdir / "assignments.csv"), sample.to_dict(orient="records"))
    (outdir / "README.md").write_text(
        "Size-matched random control for temporal_2020.\n"
        f"Sizes: train={n_train}, val={n_val}, test={n_test}.\n"
        "Pair-level random; entity overlap is expected and is not a cold-start claim.\n",
        encoding="utf-8",
    )
    (outdir / "manifest.json").write_text(json.dumps({
        "strategy": "temporal_size_matched_random",
        "sizes": counts,
        "seed": 20261107,
        "test_pairs": n_test,
        "note": "size control, not a cold-start split",
    }, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"rows": len(sample), "counts": counts}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
