"""Leakage audit for generated splits.

The audit is intentionally conservative: missing metadata for a hard check is a
failure, not a pass. Random pair splits are marked as expected-leaky rather
than failed, because they are the optimistic reference and not a cold-start
claim.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from statistics import mean, pstdev
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from .schema import as_bool, as_int, norm, pair_key, split_multi
from .splits import COLD_STRATEGIES


def _splits(assignments: Sequence[Dict[str, Any]]) -> Dict[Tuple[int, int], Dict[str, List[Dict[str, Any]]]]:
    out: Dict[Tuple[int, int], Dict[str, List[Dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    for row in assignments:
        key = (int(row.get("repeat", 0)), int(row.get("fold", 0)))
        out[key][norm(row.get("partition"))].append(row)
    return dict(out)


def _ids(rows: Iterable[Dict[str, Any]], key: str) -> Set[str]:
    return {norm(row.get(key)) for row in rows if norm(row.get(key))}


def _disease_ancestors(
    rows: Sequence[Dict[str, Any]],
    entities: Optional[Sequence[Dict[str, Any]]],
) -> Dict[str, Set[str]]:
    ancestors: Dict[str, Set[str]] = defaultdict(set)
    for row in rows:
        disease = norm(row.get("disease_id"))
        ancestors[disease] |= set(split_multi(row.get("disease_ancestors")))
    for row in entities or []:
        if norm(row.get("entity_type")).lower() in {"disease", "doid"}:
            disease = norm(row.get("entity_id"))
            ancestors[disease] |= set(split_multi(row.get("doid_ancestors")))
    return dict(ancestors)


def _related(a: str, b: str, ancestors: Dict[str, Set[str]]) -> bool:
    return a == b or a in ancestors.get(b, set()) or b in ancestors.get(a, set())


def _smd(train_values: Sequence[float], test_values: Sequence[float]) -> Optional[float]:
    if len(train_values) < 2 or len(test_values) < 2:
        return None
    pooled = ((pstdev(train_values) ** 2) + (pstdev(test_values) ** 2)) / 2.0
    if pooled == 0:
        return 0.0
    return (mean(train_values) - mean(test_values)) / (pooled ** 0.5)


def audit_assignments(
    assignments: Sequence[Dict[str, Any]],
    strategy: str,
    entities: Optional[Sequence[Dict[str, Any]]] = None,
    entity_type: str = "ncrna",
    ontology: str = "mesh",
    cutoff: Optional[int] = None,
    gap: int = 2,
    min_test_positives: int = 50,
    min_test_diseases: int = 10,
    degree_smd_threshold: float = 0.10,
    positive_pairs: Optional[Set[Tuple[str, str]]] = None,
) -> Dict[str, Any]:
    """Run hard leakage checks and return a JSON-serializable report."""
    checks: List[Dict[str, Any]] = []

    def add(check_id: str, status: str, details: str, hard: bool = True) -> None:
        checks.append({"id": check_id, "status": status, "details": details, "hard": hard})

    if not assignments:
        return {
            "strategy": strategy,
            "passed": False,
            "checks": [{"id": "A0", "status": "fail", "details": "No assignment rows", "hard": True}],
            "soft_diagnostics": {},
        }

    splits = _splits(assignments)
    if not splits:
        add("A0", "fail", "No repeat/fold groups found")
        return {"strategy": strategy, "passed": False, "checks": checks, "soft_diagnostics": {}}

    # --- A1: pair disjointness within a repeat/fold -------------------------
    pair_violations = []
    for (repeat, fold), parts in sorted(splits.items()):
        pair_parts: Dict[Tuple[str, str], Set[str]] = defaultdict(set)
        for partition, rows in parts.items():
            for row in rows:
                pair_parts[pair_key(row)].add(partition)
        for pair, found in pair_parts.items():
            if len(found) > 1:
                pair_violations.append(f"repeat={repeat},fold={fold},pair={pair},partitions={sorted(found)}")
    add(
        "A1",
        "fail" if pair_violations else "pass",
        "; ".join(pair_violations[:5]) if pair_violations else f"Checked {len(splits)} split(s)",
    )

    # --- A2/A3/A4/A5: entity overlap by strategy -----------------------------
    if strategy in {"disease_heldout", "disease_closure_heldout"}:
        violations = []
        for (repeat, fold), parts in sorted(splits.items()):
            train = _ids(parts.get("train", []), "disease_id")
            test = _ids(parts.get("test", []), "disease_id")
            val = _ids(parts.get("val", []), "disease_id")
            if train & test:
                violations.append(f"repeat={repeat},fold={fold},train/test={sorted(train & test)[:3]}")
            if train & val:
                violations.append(f"repeat={repeat},fold={fold},train/val={sorted(train & val)[:3]}")
        add("A2", "fail" if violations else "pass", "; ".join(violations[:5]) if violations else "Disease IDs disjoint")
    elif strategy == "family_heldout":
        violations = []
        for (repeat, fold), parts in sorted(splits.items()):
            def fams(rows: Sequence[Dict[str, Any]]) -> Set[str]:
                return {norm(row.get("heldout_family") or row.get("ncrna_family_id") or row.get("ncrna_id")) for row in rows}
            train, test, val = fams(parts.get("train", [])), fams(parts.get("test", [])), fams(parts.get("val", []))
            if train & test:
                violations.append(f"repeat={repeat},fold={fold},train/test={sorted(train & test)[:3]}")
            if train & val:
                violations.append(f"repeat={repeat},fold={fold},train/val={sorted(train & val)[:3]}")
        add("A3", "fail" if violations else "pass", "; ".join(violations[:5]) if violations else "Family IDs disjoint")
    elif strategy == "degree_matched":
        key = "ncrna_id" if entity_type == "ncrna" else "disease_id"
        violations = []
        for (repeat, fold), parts in sorted(splits.items()):
            train, test, val = _ids(parts.get("train", []), key), _ids(parts.get("test", []), key), _ids(parts.get("val", []), key)
            if train & test:
                violations.append(f"repeat={repeat},fold={fold},train/test={sorted(train & test)[:3]}")
            if train & val:
                violations.append(f"repeat={repeat},fold={fold},train/val={sorted(train & val)[:3]}")
        add("A4", "fail" if violations else "pass", "; ".join(violations[:5]) if violations else f"Held-out {entity_type} IDs disjoint")
    elif strategy == "cancer_heldout":
        violations = []
        for (repeat, fold), parts in sorted(splits.items()):
            train = _ids(parts.get("train", []), "disease_id")
            test = _ids(parts.get("test", []), "disease_id")
            if train & test:
                violations.append(f"repeat={repeat},fold={fold},overlap={sorted(train & test)[:3]}")
        add("A5", "fail" if violations else "pass", "; ".join(violations[:5]) if violations else "Test cancers absent from training")
    else:
        add("A2-A5", "not_applicable", f"Entity-disjointness checks do not apply to strategy={strategy}")

    # --- A6: ontology closure for cancer ------------------------------------
    if strategy == "cancer_heldout":
        ancestors = _disease_ancestors(assignments, entities)
        if not any(ancestors.values()):
            add("A6", "fail", "No DOID ancestor metadata provided for cancer split")
        else:
            violations = []
            for (repeat, fold), parts in sorted(splits.items()):
                train = _ids(parts.get("train", []), "disease_id")
                test = _ids(parts.get("test", []), "disease_id")
                for cancer in test:
                    related = sorted(d for d in train if _related(d, cancer, ancestors))
                    if related:
                        violations.append(f"repeat={repeat},fold={fold},cancer={cancer},related_train={related[:3]}")
            add("A6", "fail" if violations else "pass", "; ".join(violations[:5]) if violations else "No ancestor/descendant leakage")
    elif strategy == "disease_closure_heldout":
        def mesh_trees(value: Any) -> Set[str]:
            return {part.strip() for part in str(value or "").split(";") if part.strip()}

        def mesh_related(a: Set[str], b: Set[str]) -> bool:
            return any(
                left == right or right.startswith(left + ".") or left.startswith(right + ".")
                for left in a for right in b
            )

        violations = []
        for (repeat, fold), parts in sorted(splits.items()):
            train_rows = parts.get("train", [])
            test_rows = parts.get("test", [])
            train_diseases = _ids(train_rows, "disease_id")
            test_diseases = _ids(test_rows, "disease_id")
            if ontology == "mesh":
                tree_by_disease = {}
                for row in train_rows + test_rows:
                    tree_by_disease.setdefault(norm(row.get("disease_id")), set()).update(mesh_trees(row.get("disease_mesh_tree")))
                for test in test_diseases:
                    for train in train_diseases:
                        if mesh_related(tree_by_disease.get(test, set()), tree_by_disease.get(train, set())):
                            violations.append(f"repeat={repeat},fold={fold},test={test},related_train={train}")
                            break
            else:
                ancestors = {}
                for row in train_rows + test_rows:
                    ancestors.setdefault(norm(row.get("disease_id")), set()).update(split_multi(row.get("disease_ancestors")))
                for test in test_diseases:
                    for train in train_diseases:
                        if test == train or test in ancestors.get(train, set()) or train in ancestors.get(test, set()):
                            violations.append(f"repeat={repeat},fold={fold},test={test},related_train={train}")
                            break
        add("A6b", "fail" if violations else "pass", "; ".join(violations[:5]) if violations else f"{ontology} closure holds")
    else:
        add("A6", "not_applicable", "Cancer ontology closure only applies to cancer_heldout")

    # --- A7/A8: temporal ordering -------------------------------------------
    if strategy in {"temporal", "temporal_cold"}:
        violations = []
        missing = 0
        for (repeat, fold), parts in sorted(splits.items()):
            split_rows = [row for rows in parts.values() for row in rows]
            split_cutoff = cutoff
            if split_cutoff is None:
                values = [as_int(row.get("cutoff_year"), 0) for row in split_rows if as_int(row.get("cutoff_year"), 0)]
                split_cutoff = max(values) if values else None
            if split_cutoff is None:
                violations.append(f"repeat={repeat},fold={fold}: no cutoff provided")
                continue
            train = parts.get("train", [])
            val = parts.get("val", [])
            test = parts.get("test", [])
            for row in split_rows:
                if as_int(row.get("year"), 0) <= 0:
                    missing += 1
            bad_train = [row for row in train if as_int(row.get("year"), 0) > split_cutoff - gap]
            bad_val = [
                row for row in val
                if not (split_cutoff - gap < as_int(row.get("year"), 0) <= split_cutoff)
            ]
            bad_test = [row for row in test if as_int(row.get("year"), 0) <= split_cutoff]
            if bad_train:
                violations.append(f"repeat={repeat},fold={fold}: {len(bad_train)} train rows after cutoff-gap")
            if bad_val:
                violations.append(f"repeat={repeat},fold={fold}: {len(bad_val)} val rows outside window")
            if bad_test:
                violations.append(f"repeat={repeat},fold={fold}: {len(bad_test)} test rows at/before cutoff")
        add("A7-A8", "fail" if (violations or missing) else "pass", "; ".join(violations[:5]) if violations else ("All years ordered" if not missing else f"{missing} missing-year rows"))
    else:
        add("A7-A8", "not_applicable", "Temporal ordering only applies to temporal splits")

    # --- A9: duplicate rows -------------------------------------------------
    duplicates = []
    for (repeat, fold), parts in sorted(splits.items()):
        for partition, rows in parts.items():
            counts = Counter(pair_key(row) for row in rows)
            dup = {pair: count for pair, count in counts.items() if count > 1}
            if dup:
                duplicates.append(f"repeat={repeat},fold={fold},{partition}: {len(dup)} duplicate pairs")
    add("A9", "fail" if duplicates else "pass", "; ".join(duplicates[:5]) if duplicates else "No duplicate pair rows")

    # --- A10: empty partitions / degenerate folds --------------------------
    empty = []
    for (repeat, fold), parts in sorted(splits.items()):
        for partition in ("train", "test"):
            if not parts.get(partition):
                empty.append(f"repeat={repeat},fold={fold}: empty {partition}")
        if not parts.get("val"):
            empty.append(f"repeat={repeat},fold={fold}: empty val")
    add("A10", "fail" if empty else "pass", "; ".join(empty[:5]) if empty else "All partitions populated")

    # --- A11: test positives per disease -----------------------------------
    per_disease: Dict[str, int] = Counter()
    for parts in splits.values():
        for row in parts.get("test", []):
            if as_int(row.get("label"), 1) == 1:
                per_disease[norm(row.get("disease_id"))] += 1
    min_count = min(per_disease.values()) if per_disease else 0
    small = {d: c for d, c in per_disease.items() if c < min_test_positives}
    add(
        "A11",
        "fail" if (not per_disease or len(small) > 0 or len(per_disease) < min_test_diseases) else "pass",
        f"Test diseases={len(per_disease)}, min positives/disease={min_count}, below threshold={len(small)} (threshold={min_test_positives}); min diseases={min_test_diseases}",
    )

    # --- A12: degree SMD ----------------------------------------------------
    if strategy == "degree_matched":
        degrees: Dict[str, int] = {}
        for row in assignments:
            entity = norm(row.get("heldout_entity"))
            degrees[entity] = as_int(row.get("entity_degree"), 0)
        smds = []
        for (repeat, fold), parts in sorted(splits.items()):
            train_entities = _ids(parts.get("train", []), "ncrna_id" if entity_type == "ncrna" else "disease_id")
            test_entities = _ids(parts.get("test", []), "ncrna_id" if entity_type == "ncrna" else "disease_id")
            value = _smd([degrees.get(e, 0) for e in train_entities], [degrees.get(e, 0) for e in test_entities])
            if value is not None:
                smds.append((f"{repeat}:{fold}", value))
        worst = max((abs(v) for _, v in smds), default=None)
        add(
            "A12",
            "fail" if (worst is None or worst >= degree_smd_threshold) else "pass",
            f"max |SMD|={worst}; threshold={degree_smd_threshold}; per-fold={smds[:5]}",
        )
    else:
        add("A12", "not_applicable", "Degree SMD only applies to degree_matched")

    # --- A14: negatives absent from positive union --------------------------
    if positive_pairs is not None:
        bad_negatives = []
        for row in assignments:
            if as_int(row.get("label"), 1) == 0 and pair_key(row) in positive_pairs:
                bad_negatives.append(pair_key(row))
        add("A14", "fail" if bad_negatives else "pass", f"{len(bad_negatives)} negative rows occur in the positive union" if bad_negatives else "No negative rows in positive union")
    else:
        add("A14", "not_applicable", "No positive-pair union supplied")

    # --- A15: test nodes isolated in training graph -------------------------
    if strategy in COLD_STRATEGIES:
        violations = []
        for (repeat, fold), parts in sorted(splits.items()):
            train_rows = parts.get("train", [])
            if strategy in {"disease_heldout", "disease_closure_heldout", "cancer_heldout"}:
                test_ids = _ids(parts.get("test", []), "disease_id")
                leaked = {norm(row.get("disease_id")) for row in train_rows} & test_ids
                if leaked:
                    violations.append(f"repeat={repeat},fold={fold}: test diseases in train={sorted(leaked)[:3]}")
            elif strategy == "family_heldout":
                test_fams = {norm(row.get("heldout_family") or row.get("ncrna_family_id") or row.get("ncrna_id")) for row in parts.get("test", [])}
                train_fams = {norm(row.get("heldout_family") or row.get("ncrna_family_id") or row.get("ncrna_id")) for row in train_rows}
                leaked = train_fams & test_fams
                if leaked:
                    violations.append(f"repeat={repeat},fold={fold}: test families in train={sorted(leaked)[:3]}")
            elif strategy == "degree_matched":
                key = "ncrna_id" if entity_type == "ncrna" else "disease_id"
                leaked = _ids(train_rows, key) & _ids(parts.get("test", []), key)
                if leaked:
                    violations.append(f"repeat={repeat},fold={fold}: test entities in train={sorted(leaked)[:3]}")
        add("A15", "fail" if violations else "pass", "; ".join(violations[:5]) if violations else "Test nodes isolated")
    else:
        add("A15", "not_applicable", f"Graph isolation not asserted for strategy={strategy}")

    # --- Soft diagnostics ---------------------------------------------------
    label_counts = Counter()
    partition_counts = Counter()
    for parts in splits.values():
        for partition, rows in parts.items():
            partition_counts[partition] += len(rows)
            for row in rows:
                label_counts[f"{partition}:{as_int(row.get('label'), 1)}"] += 1

    soft = {
        "n_splits": len(splits),
        "partition_counts": dict(sorted(partition_counts.items())),
        "label_counts": dict(sorted(label_counts.items())),
        "n_test_diseases": len(per_disease),
        "min_test_positives_per_disease": min_count,
        "test_diseases_below_threshold": {d: c for d, c in sorted(small.items())},
        "n_unique_pairs": len({pair_key(row) for row in assignments}),
        "n_rows": len(assignments),
    }

    hard = [check for check in checks if check["hard"]]
    passed = all(check["status"] in {"pass", "not_applicable"} for check in hard)
    return {
        "strategy": strategy,
        "entity_type": entity_type if strategy == "degree_matched" else None,
        "cutoff": cutoff,
        "gap": gap,
        "passed": passed,
        "checks": checks,
        "soft_diagnostics": soft,
    }
