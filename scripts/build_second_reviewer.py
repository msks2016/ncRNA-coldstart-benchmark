#!/usr/bin/env python3
"""Build targeted second-reviewer sheets (~443 rows, ~350 unique strings)."""

from __future__ import annotations

import json
import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BLIND = ROOT / "data/curation/blind"
OUT = ROOT / "data/curation/second_reviewer"
SEED = 20261111


def sample_names(path: str, n: int, rng: random.Random, forced: list[str] | None = None) -> pd.DataFrame:
    df = pd.read_csv(ROOT / path, dtype=str, keep_default_na=False)
    forced = forced or []
    keep = df[df["raw_disease_name"].isin(forced)].copy()
    rest = df[~df["raw_disease_name"].isin(forced)].copy()
    take = max(0, n - len(keep))
    idx = list(rest.index)
    rng.shuffle(idx)
    return pd.concat([keep, rest.loc[idx[:take]]]).sort_values("raw_disease_name")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    # All precision rows
    pd.read_csv(BLIND / "precision_99.csv", dtype=str, keep_default_na=False).to_csv(OUT / "precision_99_B.csv", index=False)
    # 10% of 757, force the 4 remaining ambiguities
    four = ["Chagas Cardiomyopathy", "Colonic Neoplasms", "Mycobacterium Infections, Nontuberculous", "Myeloproliferative Disorders"]
    sample_names("data/curation/blind/mapped_757.csv", 76, rng, four).to_csv(OUT / "mapped_757_sample10_B.csv", index=False)
    # 10% of other pools
    sample_names("data/curation/blind/unmapped_208.csv", 21, rng).to_csv(OUT / "unmapped_208_sample10_B.csv", index=False)
    sample_names("data/curation/blind/tail_919.csv", 92, rng).to_csv(OUT / "tail_919_sample10_B.csv", index=False)
    sample_names("data/curation/blind/auto_839.csv", 84, rng).to_csv(OUT / "auto_839_sample10_B.csv", index=False)
    # Cancer and blockers need task context but no reviewer A answers
    pd.read_csv(ROOT / "data/curation/cancer_label_human_review_55.csv", dtype=str, keep_default_na=False).to_csv(OUT / "cancer_55_B.csv", index=False)
    pd.read_csv(ROOT / "data/curation/blocker_decisions_human_review_16.csv", dtype=str, keep_default_na=False).to_csv(OUT / "blockers_16_B.csv", index=False)
    files = {p.name: len(pd.read_csv(p, dtype=str, keep_default_na=False)) for p in sorted(OUT.glob("*_B.csv"))}
    summary = {"seed": SEED, "files": files, "total_rows": sum(files.values()), "note": "~350 unique strings; some rows overlap across task sheets."}
    (OUT / "targeted_manifest.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
