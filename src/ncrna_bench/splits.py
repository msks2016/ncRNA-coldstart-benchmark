"""Leakage-free split generators.

Design rules
------------
* Every split is grouped: all pairs for a held-out entity (or family, or cancer
  subtype) go to exactly one partition.
* Random pair splits are provided only as the optimistic reference.
* Temporal splits use the earliest publication year and an optional gap.
* Cancer splits exclude DOID ancestors/descendants of test and validation
  cancers from training.

The module is dependency-free. It returns plain lists of dictionaries so the
same artifacts can be audited, hashed, and later loaded by pandas/pyarrow.
"""

from __future__ import annotations

from collections import Counter, defaultdict
import random
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from .schema import as_bool, as_int, norm, pair_key, split_multi
from .io import sha256_rows

PARTITIONS = ("train", "val", "test")
COLD_STRATEGIES = {
    "disease_heldout",
    "disease_closure_heldout",
    "family_heldout",
    "cancer_heldout",
    "degree_matched",
}


def dedupe_associations(rows: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Collapse duplicate pairs, preserving the strongest label and earliest year.

    Positive evidence wins over a negative row. Multiple source/pmid values are
    joined so provenance is not silently discarded.
    """
    merged: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
    for row in rows:
        key = pair_key(row)
        if not key[1] or not key[2]:
            raise ValueError(f"Association row has an empty entity ID: {row}")
        label = 1 if as_int(row.get("label"), 1) else 0
        year = as_int(row.get("year"), 0)
        if key not in merged:
            item = dict(row)
            item["label"] = label
            item["year"] = year
            merged[key] = item
            continue
        item = merged[key]
        item["label"] = max(int(item.get("label", 0)), label)
        old_year = as_int(item.get("year"), 0)
        if year and (not old_year or year < old_year):
            item["year"] = year
        for field in ("source", "pmid"):
            values = set(split_multi(item.get(field))) | set(split_multi(row.get(field)))
            item[field] = ";".join(sorted(values))
    return list(merged.values())


def _entity_map(entities: Optional[Sequence[Dict[str, Any]]]) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    ncrna: Dict[str, Dict[str, Any]] = {}
    disease: Dict[str, Dict[str, Any]] = {}
    for row in entities or []:
        kind = norm(row.get("entity_type")).lower()
        eid = norm(row.get("entity_id"))
        if not eid:
            continue
        if kind in {"ncrna", "mirna", "lncrna", "circrna", "rna"}:
            ncrna[eid] = row
        elif kind in {"disease", "doid"}:
            disease[eid] = row
    return ncrna, disease


def enrich_associations(
    rows: Sequence[Dict[str, Any]],
    entities: Optional[Sequence[Dict[str, Any]]],
) -> List[Dict[str, Any]]:
    """Attach entity metadata needed by family and cancer splits."""
    ncrna_meta, disease_meta = _entity_map(entities)
    enriched: List[Dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        _, nid, did = pair_key(item)
        nmeta = ncrna_meta.get(nid, {})
        dmeta = disease_meta.get(did, {})
        if not norm(item.get("ncrna_type")):
            item["ncrna_type"] = norm(nmeta.get("ncrna_type") or nmeta.get("entity_subtype"))
        if not norm(item.get("ncrna_family_id")):
            item["ncrna_family_id"] = norm(
                item.get("family_id") or nmeta.get("family_id") or nmeta.get("cluster_id")
            )
        if not norm(item.get("ncrna_cluster_id")):
            item["ncrna_cluster_id"] = norm(nmeta.get("cluster_id") or nmeta.get("family_id"))
        item["disease_is_cancer"] = str(
            as_bool(item.get("is_cancer")) or as_bool(dmeta.get("is_cancer"))
        ).lower()
        ancestors = set(split_multi(item.get("doid_ancestors")))
        ancestors |= set(split_multi(dmeta.get("doid_ancestors")))
        item["disease_ancestors"] = ";".join(sorted(ancestors))
        if not norm(item.get("disease_mesh_tree")):
            item["disease_mesh_tree"] = norm(dmeta.get("mesh_tree"))
        enriched.append(item)
    return enriched


def _balanced_group_folds(
    groups: Dict[str, List[Dict[str, Any]]],
    k: int,
    rng: random.Random,
) -> List[Set[str]]:
    """Greedy load-balanced partition of groups into k folds."""
    if k < 2:
        raise ValueError("k must be >= 2")
    if len(groups) < k:
        raise ValueError(f"Need at least k={k} groups, got {len(groups)}")
    order = list(groups)
    rng.shuffle(order)
    order.sort(key=lambda group: len(groups[group]), reverse=True)
    folds: List[Set[str]] = [set() for _ in range(k)]
    loads = [0] * k
    for group in order:
        lowest = min(loads)
        candidates = [i for i, load in enumerate(loads) if load == lowest]
        target = rng.choice(candidates)
        folds[target].add(group)
        loads[target] += len(groups[group])
    return folds


def _grouped_assignments(
    rows: Sequence[Dict[str, Any]],
    group_fn: Callable[[Dict[str, Any]], str],
    strategy: str,
    k: int,
    repeats: int,
    seed: int,
    group_label: str,
) -> List[Dict[str, Any]]:
    assignments: List[Dict[str, Any]] = []
    for repeat in range(repeats):
        rng = random.Random(seed + 100003 * repeat)
        groups: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for row in rows:
            group = norm(group_fn(row))
            if not group:
                raise ValueError(f"Empty group for strategy={strategy}, row={row}")
            groups[group].append(row)
        folds = _balanced_group_folds(groups, k, rng)
        fold_of = {group: i for i, fold in enumerate(folds) for group in fold}
        for test_fold in range(k):
            val_fold = (test_fold + 1) % k
            for row in rows:
                group = norm(group_fn(row))
                fold = fold_of[group]
                partition = "test" if fold == test_fold else ("val" if fold == val_fold else "train")
                item = dict(row)
                item.update(
                    {
                        "split_id": strategy,
                        "repeat": repeat,
                        "fold": test_fold,
                        "partition": partition,
                        group_label: group,
                    }
                )
                assignments.append(item)
    return assignments


def _random_pair_assignments(
    rows: Sequence[Dict[str, Any]],
    repeats: int,
    seed: int,
    train_frac: float = 0.70,
    val_frac: float = 0.15,
) -> List[Dict[str, Any]]:
    assignments: List[Dict[str, Any]] = []
    for repeat in range(repeats):
        rng = random.Random(seed + 7919 * repeat)
        by_label: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
        for row in rows:
            by_label[1 if as_int(row.get("label"), 1) else 0].append(row)
        for label, group in by_label.items():
            rng.shuffle(group)
            n = len(group)
            if n < 3:
                n_train, n_val, n_test = n, 0, 0
            else:
                n_test = max(1, int(round(n * (1.0 - train_frac - val_frac))))
                n_val = max(1, int(round(n * val_frac)))
                n_train = n - n_test - n_val
                if n_train < 1:
                    n_train, n_val, n_test = n - 2, 1, 1
            for i, row in enumerate(group):
                partition = "train" if i < n_train else ("val" if i < n_train + n_val else "test")
                item = dict(row)
                item.update(
                    {
                        "split_id": "random",
                        "repeat": repeat,
                        "fold": 0,
                        "partition": partition,
                        "random_stratum": str(label),
                    }
                )
                assignments.append(item)
    return assignments


def _degree_folds(
    rows: Sequence[Dict[str, Any]],
    entity_key: str,
    k: int,
    rng: random.Random,
) -> Tuple[List[Set[str]], Dict[str, int]]:
    degrees = Counter(norm(row.get(entity_key)) for row in rows)
    entities = list(degrees)
    rng.shuffle(entities)
    entities.sort(key=lambda entity: degrees[entity], reverse=True)
    folds: List[Set[str]] = [set() for _ in range(k)]
    for idx, entity in enumerate(entities):
        cycle, pos = divmod(idx, k)
        if cycle % 2:
            pos = k - 1 - pos
        folds[pos].add(entity)
    return folds, degrees


def _degree_matched_assignments(
    rows: Sequence[Dict[str, Any]],
    entity_type: str,
    k: int,
    repeats: int,
    seed: int,
) -> List[Dict[str, Any]]:
    entity_key = "ncrna_id" if entity_type == "ncrna" else "disease_id"
    strategy = "degree_matched"
    assignments: List[Dict[str, Any]] = []
    for repeat in range(repeats):
        rng = random.Random(seed + 104729 * repeat)
        folds, degrees = _degree_folds(rows, entity_key, k, rng)
        fold_of = {entity: i for i, fold in enumerate(folds) for entity in fold}
        for test_fold in range(k):
            val_fold = (test_fold + 1) % k
            for row in rows:
                entity = norm(row.get(entity_key))
                fold = fold_of[entity]
                partition = "test" if fold == test_fold else ("val" if fold == val_fold else "train")
                item = dict(row)
                item.update(
                    {
                        "split_id": strategy,
                        "repeat": repeat,
                        "fold": test_fold,
                        "partition": partition,
                        "heldout_entity_type": entity_type,
                        "heldout_entity": entity,
                        "entity_degree": degrees[entity],
                    }
                )
                assignments.append(item)
    return assignments


def _is_related(a: str, b: str, ancestors: Dict[str, Set[str]]) -> bool:
    if a == b:
        return True
    return a in ancestors.get(b, set()) or b in ancestors.get(a, set())


def _mesh_trees(value: Any) -> Set[str]:
    return {part.strip() for part in str(value or "").split(";") if part.strip()}


def _mesh_related(a: Set[str], b: Set[str]) -> bool:
    for left in a:
        for right in b:
            if left == right or right.startswith(left + ".") or left.startswith(right + "."):
                return True
    return False


def _grouped_assignments_closure(
    rows: Sequence[Dict[str, Any]],
    ontology: str,
    k: int,
    repeats: int,
    seed: int,
) -> List[Dict[str, Any]]:
    """Group folds and exclude ontology relatives of test/validation diseases.

    MeSH uses dotted tree prefixes; DOID uses the ancestor field. A row whose
    disease is related to a test or validation disease is dropped from training.
    """
    if ontology not in {"mesh", "doid"}:
        raise ValueError("ontology must be 'mesh' or 'doid'")
    assignments: List[Dict[str, Any]] = []
    # Build disease metadata once; recomputing it inside every fold was the
    # dominant cost of the 10-repeat closure run.
    groups_all: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups_all[norm(row.get("disease_id"))].append(row)
    all_diseases = list(groups_all)
    if ontology == "mesh":
        tree_map = {
            disease: _mesh_trees(next(iter(groups_all[disease])).get("disease_mesh_tree"))
            for disease in all_diseases
        }
        def is_ancestor(ancestor: str, descendant: str) -> bool:
            return any(
                right == left or right.startswith(left + ".")
                for left in tree_map[ancestor] for right in tree_map[descendant]
            )
    else:
        anc_map = {
            disease: set(split_multi(next(iter(groups_all[disease])).get("disease_ancestors")))
            for disease in all_diseases
        }
        def is_ancestor(ancestor: str, descendant: str) -> bool:
            return ancestor in anc_map[descendant]

    def related(disease: str, other: str) -> bool:
        if disease == other:
            return True
        if ontology == "mesh":
            return _mesh_related(tree_map.get(disease, set()), tree_map.get(other, set()))
        return disease in anc_map.get(other, set()) or other in anc_map.get(disease, set())

    # Precompute the full relatedness graph once. The previous version called
    # related() for every disease x test disease x fold x repeat.
    related_sets: Dict[str, Set[str]] = {disease: set() for disease in all_diseases}
    for i, left in enumerate(all_diseases):
        for right in all_diseases[i + 1:]:
            if related(left, right):
                related_sets[left].add(right)
                related_sets[right].add(left)

    for repeat in range(repeats):
        rng = random.Random(seed + 15485863 * repeat)
        groups = groups_all
        leaves = [
            disease for disease in all_diseases
            if not any(is_ancestor(disease, other) for other in all_diseases if other != disease)
        ]
        if len(leaves) < k:
            raise ValueError(f"Need at least k={k} leaf diseases for ontology closure, got {len(leaves)}")
        folds = _balanced_group_folds({disease: groups[disease] for disease in leaves}, k, rng)

        for test_fold in range(k):
            val_fold = (test_fold + 1) % k
            test_diseases = set(folds[test_fold])
            val_diseases = set(folds[val_fold])
            related_to_test = set(test_diseases)
            for test in test_diseases:
                related_to_test |= related_sets[test]
            related_to_test -= test_diseases
            related_to_val = set(val_diseases)
            for val in val_diseases:
                related_to_val |= related_sets[val]
            related_to_val -= val_diseases
            for row in rows:
                disease = norm(row.get("disease_id"))
                if disease in test_diseases:
                    partition = "test"
                elif disease in val_diseases:
                    if disease in related_to_test:
                        continue
                    partition = "val"
                elif disease in related_to_test or disease in related_to_val:
                    continue
                else:
                    partition = "train"
                item = dict(row)
                item.update(
                    {
                        "split_id": "disease_closure_heldout",
                        "repeat": repeat,
                        "fold": test_fold,
                        "partition": partition,
                        "heldout_disease": disease,
                        "ontology": ontology,
                    }
                )
                assignments.append(item)
    return assignments


def _cancer_assignments(
    rows: Sequence[Dict[str, Any]],
    k: int,
    repeats: int,
    seed: int,
) -> List[Dict[str, Any]]:
    cancer_rows = [row for row in rows if as_bool(row.get("disease_is_cancer"))]
    if not cancer_rows:
        raise ValueError("No cancer rows found; set disease_is_cancer/is_cancer in entities")
    all_diseases = {norm(row.get("disease_id")) for row in rows}
    ancestors: Dict[str, Set[str]] = defaultdict(set)
    for row in rows:
        disease = norm(row.get("disease_id"))
        ancestors[disease] |= set(split_multi(row.get("disease_ancestors")))
    cancer_ids = sorted({norm(row.get("disease_id")) for row in cancer_rows})
    if len(cancer_ids) < k:
        raise ValueError(f"Need at least k={k} cancer diseases, got {len(cancer_ids)}")

    assignments: List[Dict[str, Any]] = []
    for repeat in range(repeats):
        rng = random.Random(seed + 1299709 * repeat)
        groups: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for row in cancer_rows:
            groups[norm(row.get("disease_id"))].append(row)
        folds = _balanced_group_folds(groups, k, rng)
        for test_fold in range(k):
            val_fold = (test_fold + 1) % k
            test_cancers = set(folds[test_fold])
            val_cancers = set(folds[val_fold])
            related = set()
            for disease in all_diseases:
                if disease in test_cancers or disease in val_cancers:
                    continue
                if any(_is_related(disease, cancer, ancestors) for cancer in test_cancers | val_cancers):
                    related.add(disease)
            for row in rows:
                disease = norm(row.get("disease_id"))
                is_cancer = as_bool(row.get("disease_is_cancer"))
                if disease in test_cancers:
                    partition = "test"
                elif disease in val_cancers:
                    partition = "val"
                elif (not is_cancer) and disease not in related:
                    partition = "train"
                else:
                    continue
                item = dict(row)
                item.update(
                    {
                        "split_id": "cancer_heldout",
                        "repeat": repeat,
                        "fold": test_fold,
                        "partition": partition,
                        "cancer_fold": test_fold,
                        "excluded_related_disease": str(disease in related).lower(),
                    }
                )
                assignments.append(item)
    return assignments


def _temporal_assignments(
    rows: Sequence[Dict[str, Any]],
    cutoffs: Sequence[int],
    gap: int,
    cold_only: bool,
) -> List[Dict[str, Any]]:
    first_year: Dict[Tuple[str, str], int] = {}
    for row in rows:
        _, nid, did = pair_key(row)
        year = as_int(row.get("year"), 0)
        if year <= 0:
            continue
        for key in (("ncrna", nid), ("disease", did)):
            if key not in first_year or year < first_year[key]:
                first_year[key] = year

    assignments: List[Dict[str, Any]] = []
    for repeat, cutoff in enumerate(cutoffs):
        for row in rows:
            year = as_int(row.get("year"), 0)
            if year <= 0:
                continue
            _, nid, did = pair_key(row)
            if year <= cutoff - gap:
                partition = "train"
            elif year <= cutoff:
                partition = "val"
            else:
                partition = "test"
            if partition == "test" and cold_only:
                ncrna_new = first_year.get(("ncrna", nid), 10**9) > cutoff
                disease_new = first_year.get(("disease", did), 10**9) > cutoff
                if not (ncrna_new or disease_new):
                    continue
            item = dict(row)
            item.update(
                {
                    "split_id": "temporal_cold" if cold_only else "temporal",
                    "repeat": repeat,
                    "fold": 0,
                    "partition": partition,
                    "cutoff_year": cutoff,
                    "gap_years": gap,
                }
            )
            assignments.append(item)
    return assignments


def make_splits(
    rows: Sequence[Dict[str, Any]],
    entities: Optional[Sequence[Dict[str, Any]]] = None,
    strategy: str = "disease_heldout",
    k: int = 5,
    repeats: int = 10,
    seed: int = 20261107,
    entity_type: str = "ncrna",
    cutoffs: Optional[Sequence[int]] = None,
    gap: int = 2,
    temporal_cold: bool = False,
    ontology: str = "mesh",
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Generate a split and return (assignments, manifest metadata)."""
    if not rows:
        raise ValueError("No association rows")
    rows = dedupe_associations(rows)
    rows = enrich_associations(rows, entities)

    if strategy == "random":
        assignments = _random_pair_assignments(rows, repeats=repeats, seed=seed)
    elif strategy == "disease_heldout":
        assignments = _grouped_assignments(
            rows, lambda row: norm(row.get("disease_id")), strategy, k, repeats, seed, "heldout_disease"
        )
    elif strategy == "family_heldout":
        def family(row: Dict[str, Any]) -> str:
            return norm(
                row.get("ncrna_family_id")
                or row.get("ncrna_cluster_id")
                or row.get("ncrna_id")
            )

        assignments = _grouped_assignments(
            rows, family, strategy, k, repeats, seed, "heldout_family"
        )
    elif strategy == "disease_closure_heldout":
        if ontology not in {"mesh", "doid"}:
            raise ValueError("ontology must be 'mesh' or 'doid'")
        assignments = _grouped_assignments_closure(rows, ontology=ontology, k=k, repeats=repeats, seed=seed)
    elif strategy == "cancer_heldout":
        assignments = _cancer_assignments(rows, k=k, repeats=repeats, seed=seed)
    elif strategy == "degree_matched":
        assignments = _degree_matched_assignments(
            rows, entity_type=entity_type, k=k, repeats=repeats, seed=seed
        )
    elif strategy in {"temporal", "temporal_cold"}:
        if not cutoffs:
            raise ValueError("Temporal split requires at least one cutoff year")
        assignments = _temporal_assignments(
            rows, cutoffs=cutoffs, gap=gap, cold_only=(strategy == "temporal_cold")
        )
    else:
        raise ValueError(f"Unknown strategy: {strategy}")

    counts = Counter((item["partition"]) for item in assignments)
    fold_counts = Counter((item["repeat"], item["fold"], item["partition"]) for item in assignments)
    manifest = {
        "strategy": strategy,
        "k": k,
        "repeats": repeats,
        "seed": seed,
        "entity_type": entity_type if strategy == "degree_matched" else None,
        "ontology": ontology if strategy == "disease_closure_heldout" else None,
        "cutoffs": list(cutoffs) if cutoffs else None,
        "gap": gap if strategy in {"temporal", "temporal_cold"} else None,
        "temporal_cold": temporal_cold or strategy == "temporal_cold",
        "n_associations": len(rows),
        "partition_counts": dict(sorted(counts.items())),
        "fold_counts": {
            f"{repeat}:{fold}:{partition}": count
            for (repeat, fold, partition), count in sorted(fold_counts.items())
        },
        "assignment_hash": sha256_rows(
            assignments,
            ["split_id", "repeat", "fold", "partition", "ncrna_id", "disease_id", "label", "year"],
        ),
        "n_unique_pairs": len({pair_key(row) for row in rows}),
    }
    return assignments, manifest


def derive_entity_assignments(
    assignments: Sequence[Dict[str, Any]],
    entity_type: str,
) -> List[Dict[str, Any]]:
    """Create an entity-level view for inspection and frozen-split archives."""
    entity_key = "ncrna_id" if entity_type == "ncrna" else "disease_id"
    by_key: Dict[Tuple[int, int, str], Dict[str, Any]] = {}
    for row in assignments:
        key = (int(row["repeat"]), int(row["fold"]), norm(row.get(entity_key)))
        item = by_key.get(key)
        if item is None:
            item = {
                "repeat": row["repeat"],
                "fold": row["fold"],
                "entity_type": entity_type,
                "entity_id": norm(row.get(entity_key)),
                "partitions": set(),
                "n_pairs": 0,
            }
            by_key[key] = item
        item["partitions"].add(row["partition"])
        item["n_pairs"] += 1
    output: List[Dict[str, Any]] = []
    for item in by_key.values():
        item = dict(item)
        item["partition"] = ";".join(sorted(item.pop("partitions")))
        output.append(item)
    return output
