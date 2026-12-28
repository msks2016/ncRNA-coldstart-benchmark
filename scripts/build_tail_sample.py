#!/usr/bin/env python3
"""Draw a stratified human-curation sample from the 919 unreviewed tail."""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
N = 200
SEED = 20261108


def source_group(row) -> str:
    flags = [int(row["n_HMDD"]) > 0, int(row["n_LncRNADisease"]) > 0, int(row["n_CircR2Disease"]) > 0]
    if sum(flags) > 1:
        return "multi"
    if flags[0]:
        return "HMDD"
    if flags[1]:
        return "LncRNADisease"
    return "CircR2Disease"


def allocate(counts: dict[str, int], n: int) -> dict[str, int]:
    total = sum(counts.values())
    raw = {key: n * value / total for key, value in counts.items()}
    alloc = {key: max(1, math.floor(value)) for key, value in raw.items()}
    while sum(alloc.values()) > n:
        key = max((k for k in alloc if alloc[k] > 1), key=lambda k: alloc[k] - raw[k])
        alloc[key] -= 1
    while sum(alloc.values()) < n:
        key = max(raw, key=lambda k: raw[k] - alloc[k])
        alloc[key] += 1
    return alloc


def main() -> int:
    mapping = pd.read_csv(ROOT / "data/interim/disease_mapping_v1.0.csv", dtype=str, keep_default_na=False)
    tail = mapping[mapping["review_status"] == "review"].copy()
    tail["nrec"] = pd.to_numeric(tail["n_records_total"], errors="coerce").fillna(0).astype(int)
    tail["record_bin"] = pd.cut(
        tail["nrec"], bins=[0, 1, 4, 10, 10**9], labels=["1", "2-4", "5-10", "11+"]
    ).astype(str)
    tail["source_group"] = tail.apply(source_group, axis=1)
    tail["stratum"] = tail["concept_type"] + "|" + tail["record_bin"] + "|" + tail["source_group"]
    counts = tail["stratum"].value_counts().to_dict()
    alloc = allocate(counts, N)
    rng = random.Random(SEED)
    picked = []
    for stratum, take in sorted(alloc.items()):
        frame = tail[tail["stratum"] == stratum]
        indices = list(frame.index)
        rng.shuffle(indices)
        picked.extend(indices[: min(take, len(indices))])
    sample = tail.loc[picked].copy()
    # If a stratum was capped, fill from the remaining pool.
    if len(sample) < N:
        remaining = [i for i in tail.index if i not in set(sample.index)]
        rng.shuffle(remaining)
        sample = pd.concat([sample, tail.loc[remaining[: N - len(sample)]]])
    sample = sample.sort_values(["stratum", "n_records_total", "raw_disease_name"], ascending=[True, False, True])
    out = pd.DataFrame({
        "raw_disease_name": sample["raw_disease_name"],
        "stratum": sample["stratum"],
        "concept_type": sample["concept_type"],
        "n_records_total": sample["n_records_total"],
        "n_HMDD": sample["n_HMDD"],
        "n_LncRNADisease": sample["n_LncRNADisease"],
        "n_CircR2Disease": sample["n_CircR2Disease"],
        "v1_suggestion_concept": sample["concept_id"],
        "v1_suggestion_concept_type": sample["concept_type"],
        "v1_suggestion_concept_name": sample["concept_name"],
        "v1_suggestion_doid": sample["final_doid"],
        "v1_suggestion_name": sample["final_name"],
        "v1_relation": sample["mapping_relation"],
        "review_decision": "",
        "review_concept": "",
        "review_doid": "",
        "review_relation": "",
        "review_notes": "",
        "reviewer_id": "",
        "reviewed_at": "",
    })
    path = ROOT / "data/curation/tail_sample_200_v1.csv"
    out.to_csv(path, index=False)
    summary = {
        "tail_strings": int(len(tail)),
        "tail_records": int(tail["nrec"].sum()),
        "sample_size": int(len(out)),
        "seed": SEED,
        "strata": counts,
        "allocated": alloc,
        "source_group_in_sample": out.apply(source_group, axis=1).value_counts().to_dict(),
        "concept_type_in_sample": out["concept_type"].value_counts().to_dict(),
        "records_in_sample": int(pd.to_numeric(out["n_records_total"], errors="coerce").fillna(0).sum()),
    }
    (ROOT / "data/processed/tail_sample_200_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
