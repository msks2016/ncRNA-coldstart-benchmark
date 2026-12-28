"""Shared schema and small parsing helpers.

The project deliberately keeps the core split/audit code dependency-free so that
Gate 2 can run before the modeling environment is installed.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional

#: Canonical positive-association columns. Extra columns are preserved.
ASSOCIATION_COLUMNS = [
    "ncrna_id",
    "disease_id",
    "label",
    "year",
    "ncrna_type",
    "source",
    "pmid",
]

#: Entity metadata columns used by the split generator and audit.
ENTITY_COLUMNS = [
    "entity_type",       # ncrna | disease
    "entity_id",
    "ncrna_type",        # miRNA | lncRNA | circRNA
    "disease_name",
    "family_id",         # miRNA family / lncRNA cluster, optional
    "cluster_id",        # sequence cluster, optional
    "mesh_tree",         # semicolon-separated MeSH tree numbers
    "doid",              # DOID id when available
    "is_cancer",         # true/false for disease rows
    "doid_ancestors",    # semicolon-separated DOID IDs
    "degree",            # optional cached positive degree
]

TRUE_VALUES = {"1", "true", "t", "yes", "y", "cancer", "neoplasm"}


def norm(value: Any) -> str:
    """Return a stripped string, treating None as an empty string."""
    if value is None:
        return ""
    return str(value).strip()


def as_bool(value: Any) -> bool:
    return norm(value).lower() in TRUE_VALUES


def as_int(value: Any, default: int = 0) -> int:
    text = norm(value)
    if not text:
        return default
    try:
        return int(float(text))
    except ValueError:
        return default


def split_multi(value: Any) -> List[str]:
    """Split a semicolon/comma/pipe-separated ontology or ID field."""
    text = norm(value)
    if not text:
        return []
    for sep in (";", "|", ","):
        if sep in text:
            return [part.strip() for part in text.split(sep) if part.strip()]
    return [text]


def pair_key(row: Dict[str, Any]) -> tuple:
    # Include ncRNA type: the same symbol can appear as both a circRNA and an
    # lncRNA in LncRNADisease/CircR2Disease.
    return (
        norm(row.get("ncrna_type")),
        norm(row.get("ncrna_id")),
        norm(row.get("disease_id")),
    )


def require_columns(rows: Iterable[Dict[str, Any]], columns: Iterable[str], name: str) -> None:
    rows = list(rows)
    if not rows:
        raise ValueError(f"{name} is empty")
    missing = [c for c in columns if c not in rows[0]]
    if missing:
        raise ValueError(f"{name} is missing required columns: {missing}")
