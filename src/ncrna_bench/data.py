"""Canonical ingestion for HMDD, LncRNADisease, and CircR2Disease.

The functions return pandas DataFrames with a common schema so the rest of the
pipeline is source-agnostic. Raw files are never modified.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd


CANONICAL_COLUMNS = [
    "ncrna_id",
    "ncrna_type",
    "disease_name",
    "label",
    "year",
    "pmid",
    "source",
    "source_version",
    "evidence_type",
    "causality",
    "species",
    "evidence_tier",
    "raw_record_id",
]


def _clean_pmid(value: Any) -> str:
    text = str(value or "").strip()
    text = text.replace(".0", "") if text.endswith(".0") else text
    match = re.search(r"\d{6,9}", text)
    return match.group(0) if match else ""


def _load_years(path: Optional[str]) -> Dict[str, Optional[int]]:
    if not path or not Path(path).exists():
        return {}
    return json.load(open(path, encoding="utf-8"))


def _year(pmid: str, years: Dict[str, Optional[int]]) -> int:
    value = years.get(str(pmid))
    return int(value) if value else 0


def load_hmdd(path: str, years_path: Optional[str] = None) -> pd.DataFrame:
    years = _load_years(years_path)
    df = pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False)
    required = {"PMID", "miRNA", "disease", "code"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"HMDD missing columns: {sorted(missing)}")
    # HMDD also contains viral miRNAs and cluster labels. The benchmark is
    # human ncRNA-disease, so keep human hsa- entries for the primary analysis.
    df = df[df["miRNA"].str.strip().str.lower().str.startswith("hsa-")].copy()
    out = pd.DataFrame(
        {
            "ncrna_id": df["miRNA"].str.strip().str.lower(),
            "ncrna_type": "miRNA",
            "disease_name": df["disease"].str.strip(),
            "label": 1,
            "pmid": df["PMID"].map(_clean_pmid),
            "source": "HMDD",
            "source_version": "v4.0",
            "evidence_type": df["code"].str.strip(),
            "causality": "Yes",
            "species": "Homo sapiens",
            "evidence_tier": df["code"].str.strip().eq("other").map({True: "sensitivity", False: "main"}),
            "raw_record_id": [f"HMDD:{i}" for i in range(len(df))],
        }
    )
    out["year"] = out["pmid"].map(lambda p: _year(p, years))
    return out[CANONICAL_COLUMNS]


def load_lncrnadisease(path: str, years_path: Optional[str] = None) -> pd.DataFrame:
    years = _load_years(years_path)
    df = pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False)
    required = {"ncRNA Symbol", "ncRNA Category", "Species", "Disease Name", "PubMed ID", "Causality"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"LncRNADisease missing columns: {sorted(missing)}")
    keep = (
        df["Species"].str.strip().str.lower().eq("homo sapiens")
        & df["ncRNA Category"].str.strip().str.lower().eq("lncrna")
    )
    df = df[keep].copy()
    out = pd.DataFrame(
        {
            "ncrna_id": df["ncRNA Symbol"].str.strip().str.upper(),
            "ncrna_type": "lncRNA",
            "disease_name": df["Disease Name"].str.strip(),
            "label": 1,
            "pmid": df["PubMed ID"].map(_clean_pmid),
            "source": "LncRNADisease",
            "source_version": "v3.0",
            "evidence_type": df.get("Validated Method", pd.Series("", index=df.index)).fillna("").astype(str),
            "causality": df["Causality"].fillna("").astype(str).str.strip(),
            "species": "Homo sapiens",
            "evidence_tier": df["Causality"].str.strip().str.lower().eq("yes").map({True: "main", False: "sensitivity"}),
            "raw_record_id": [f"LNC:{i}" for i in df.index],
        }
    )
    out["year"] = out["pmid"].map(lambda p: _year(p, years))
    return out[CANONICAL_COLUMNS]


def load_circr2disease(path: str, years_path: Optional[str] = None) -> pd.DataFrame:
    years = _load_years(years_path)
    df = pd.read_excel(path, dtype=str, keep_default_na=False)
    required = {"circRNA Name", "Disease Name", "PubMed ID", "Species"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CircR2Disease missing columns: {sorted(missing)}")
    keep = df["Species"].str.strip().str.lower().isin({"human", "homo sapiens"})
    df = df[keep].copy()
    out = pd.DataFrame(
        {
            "ncrna_id": df["circRNA Name"].str.strip().str.upper(),
            "ncrna_type": "circRNA",
            "disease_name": df["Disease Name"].str.strip(),
            "label": 1,
            "pmid": df["PubMed ID"].map(_clean_pmid),
            "source": "CircR2Disease",
            "source_version": "v2.0",
            "evidence_type": df.get("Experimental techniques", pd.Series("", index=df.index)).fillna("").astype(str),
            "causality": "Yes",
            "species": "Homo sapiens",
            "evidence_tier": "main",
            "raw_record_id": [f"CIRC:{i}" for i in df.index],
        }
    )
    out["year"] = out["pmid"].map(lambda p: _year(p, years))
    return out[CANONICAL_COLUMNS]


def aggregate_associations(df: pd.DataFrame, by_doid: bool = False) -> pd.DataFrame:
    """Collapse records to unique ncRNA-disease pairs, preserving provenance."""
    disease_key = "disease_id" if by_doid else "disease_name"
    group_cols = ["ncrna_id", "ncrna_type", disease_key]
    rows = []
    for key, group in df.groupby(group_cols, dropna=False):
        nid, ntype, disease = key
        years = [int(y) for y in group["year"].tolist() if int(y) > 0]
        rows.append(
            {
                "ncrna_id": nid,
                "ncrna_type": ntype,
                "disease_name": group["disease_name"].iloc[0],
                disease_key: disease,
                "label": int(group["label"].max()),
                "year": min(years) if years else 0,
                "pmids": ";".join(sorted({str(p) for p in group["pmid"] if str(p)})),
                "sources": ";".join(sorted({str(s) for s in group["source"] if str(s)})),
                "n_records": int(len(group)),
                "n_main_records": int((group["evidence_tier"] == "main").sum()),
                "evidence_main": int((group["evidence_tier"] == "main").any()),
                "evidence_types": ";".join(sorted({str(e) for e in group["evidence_type"] if str(e)})[:20]),
            }
        )
    return pd.DataFrame(rows)


def coverage_report(associations: pd.DataFrame, mapping: pd.DataFrame) -> pd.DataFrame:
    mapping = mapping.copy()
    mapping["is_mapped"] = mapping["final_doid"].astype(str).str.strip().ne("")
    rows = []
    for source, group in associations.groupby("source"):
        names = group["disease_name"].dropna().astype(str).str.strip()
        distinct = set(names[names.ne("")])
        mapped_names = set(mapping.loc[mapping["is_mapped"], "raw_disease_name"].astype(str))
        row_mapped = names.isin(mapped_names).mean() if len(names) else 0.0
        rows.append(
            {
                "source": source,
                "records": len(group),
                "distinct_disease_strings": len(distinct),
                "mapped_distinct": len(distinct & mapped_names),
                "distinct_coverage": len(distinct & mapped_names) / len(distinct) if distinct else 0.0,
                "record_coverage": row_mapped,
            }
        )
    return pd.DataFrame(rows).sort_values("source")
