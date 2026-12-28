"""Synthetic demo data for smoke-testing splits and audits.

This is not a scientific dataset. It is designed to exercise every split family:
cancer ontology closure, family clusters, degree imbalance, temporal years, and
negative-free positive-only association tables.
"""

from __future__ import annotations

import random
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

from .io import write_csv, write_json


def generate_demo(outdir: str, seed: int = 20261107) -> Dict[str, str]:
    rng = random.Random(seed)
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)

    n_ncrna = 60
    n_disease = 20
    diseases: List[Dict[str, Any]] = []
    for i in range(n_disease):
        disease_id = f"DOID:{1000 + i:04d}"
        is_cancer = i < 6
        if is_cancer:
            # DOID:1006 is a non-cancer ancestor used to test closure exclusion.
            ancestors = "DOID:162;DOID:1006"
        elif i == 6:
            # A non-cancer disease that is an ancestor of every demo cancer.
            ancestors = ""
        else:
            ancestors = f"DOID:{9000 + i:04d}"
        diseases.append(
            {
                "entity_type": "disease",
                "entity_id": disease_id,
                "name": f"demo disease {i}",
                "is_cancer": "true" if is_cancer else "false",
                "doid_ancestors": ancestors,
            }
        )

    ncrnas: List[Dict[str, Any]] = []
    for i in range(n_ncrna):
        if i < 30:
            ncrna_type = "miRNA"
            family = f"MIRFAM_{i % 6}"
            cluster = f"SEQCLUSTER_{i % 10}"
        else:
            ncrna_type = "lncRNA"
            family = ""
            cluster = f"SEQCLUSTER_{i % 10}"
        ncrnas.append(
            {
                "entity_type": "ncrna",
                "entity_id": f"NC{i:04d}",
                "ncrna_type": ncrna_type,
                "family_id": family,
                "cluster_id": cluster,
                "sequence": "".join(rng.choice("ACGU") for _ in range(40)),
            }
        )

    associations: List[Dict[str, Any]] = []
    positive_pairs = set()
    for disease in diseases:
        did = disease["entity_id"]
        degree = rng.randint(18, 34)
        chosen = rng.sample(ncrnas, degree)
        for ncrna in chosen:
            nid = ncrna["entity_id"]
            if (nid, did) in positive_pairs:
                continue
            positive_pairs.add((nid, did))
            year = rng.randint(2005, 2022)
            associations.append(
                {
                    "ncrna_id": nid,
                    "disease_id": did,
                    "label": 1,
                    "year": year,
                    "ncrna_type": ncrna["ncrna_type"],
                    "source": "demo",
                    "pmid": f"PMID{year}{rng.randint(1000, 9999)}",
                }
            )

    # Cached degrees are useful for the degree-matched audit.
    ncrna_degree = Counter(row["ncrna_id"] for row in associations)
    disease_degree = Counter(row["disease_id"] for row in associations)
    for ncrna in ncrnas:
        ncrna["degree"] = ncrna_degree[ncrna["entity_id"]]
    for disease in diseases:
        disease["degree"] = disease_degree[disease["entity_id"]]

    entities = ncrnas + diseases
    write_csv(str(out / "associations.csv"), associations)
    write_csv(str(out / "entities.csv"), entities)
    write_json(
        str(out / "demo_summary.json"),
        {
            "seed": seed,
            "n_associations": len(associations),
            "n_ncrna": len(ncrnas),
            "n_disease": len(diseases),
            "n_cancer_diseases": sum(1 for d in diseases if d["is_cancer"] == "true"),
            "note": "synthetic smoke-test data; not for scientific claims",
        },
    )
    return {
        "associations": str(out / "associations.csv"),
        "entities": str(out / "entities.csv"),
        "summary": str(out / "demo_summary.json"),
    }
