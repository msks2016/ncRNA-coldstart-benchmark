#!/usr/bin/env python3
"""Write a manifest of raw downloads (path, URL, size, SHA-256, license note)."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.io import sha256_file

SOURCES = [
    {
        "name": "HMDD v4.0",
        "path": "data/raw/hmdd_v4/alldata_v4.txt",
        "url": "http://www.cuilab.cn/static/hmdd3/data/alldata_v4.txt",
        "license_note": "Freely accessible database; check HMDD terms before redistribution.",
    },
    {
        "name": "HMDD v4.0 disease mapping table",
        "path": "data/raw/hmdd_v4/disease_mapping2019.txt",
        "url": "http://www.cuilab.cn/static/hmdd3/data/disease_mapping2019.txt",
        "license_note": "HMDD supplementary table; mapping aid only.",
    },
    {
        "name": "LncRNADisease v3.0 all ncRNA-disease data",
        "path": "data/raw/lncrnadisease_v3/website_alldata.tsv",
        "url": "http://www.rnanut.net/lncrnadisease/static/download/website_alldata.tsv",
        "license_note": "Freely accessible database; check LncRNADisease terms before redistribution.",
    },
    {
        "name": "LncRNADisease v3.0 causal subset",
        "path": "data/raw/lncrnadisease_v3/website_causal_data.tsv",
        "url": "http://www.rnanut.net/lncrnadisease/static/download/website_causal_data.tsv",
        "license_note": "Freely accessible database; check terms before redistribution.",
    },
    {
        "name": "CircR2Disease v2.0 entries",
        "path": "data/raw/circr2disease_v2/circRNA-disease_entries.xlsx",
        "url": "https://github.com/bioinforlab/CircR2Disease-v2.0",
        "license_note": "Copyright Shaanxi Normal University; do not redistribute raw data without permission.",
    },
    {
        "name": "Human Disease Ontology",
        "path": "data/raw/doid/doid.obo",
        "url": "https://github.com/DiseaseOntology/HumanDiseaseOntology",
        "license_note": "CC BY 4.0 (verify current DOID release terms).",
    },
    {
        "name": "MONDO ontology (crosswalk aid)",
        "path": "data/raw/mondo/mondo-edit.obo",
        "url": "https://github.com/monarch-initiative/mondo",
        "license_note": "CC BY 4.0 (verify current MONDO release terms).",
    },
]


def main() -> int:
    out = []
    for source in SOURCES:
        path = ROOT / source["path"]
        if not path.exists():
            continue
        out.append(
            {
                **source,
                "bytes": path.stat().st_size,
                "sha256": sha256_file(str(path)),
                "accessed_at": datetime.now(timezone.utc).isoformat(),
            }
        )
    manifest = {
        "project": "Cold-start generalization in ncRNA-disease association prediction",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "note": "Raw data are not redistributed. This manifest records provenance and hashes.",
        "files": out,
    }
    path = ROOT / "data/raw/MANIFEST.json"
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"manifest": str(path), "files": len(out)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
