"""Command-line entry point for the Gate 2 scaffold."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import __version__
from .audit import audit_assignments
from .demo import generate_demo
from .io import ensure_dir, read_csv, sha256_file, write_csv, write_json
from .schema import pair_key
from .splits import derive_entity_assignments, make_splits

STRATEGIES = [
    "random",
    "disease_heldout",
    "disease_closure_heldout",
    "family_heldout",
    "cancer_heldout",
    "degree_matched",
    "temporal",
    "temporal_cold",
]


def _load_entities(path: Optional[str]) -> Optional[List[Dict[str, Any]]]:
    return read_csv(path) if path else None


def cmd_demo(args: argparse.Namespace) -> int:
    paths = generate_demo(args.outdir, seed=args.seed)
    print(json.dumps(paths, indent=2))
    return 0


def cmd_make_splits(args: argparse.Namespace) -> int:
    rows = read_csv(args.associations)
    entities = _load_entities(args.entities)
    assignments, manifest = make_splits(
        rows,
        entities=entities,
        strategy=args.strategy,
        k=args.k,
        repeats=args.repeats,
        seed=args.seed,
        entity_type=args.entity_type,
        cutoffs=args.cutoffs,
        gap=args.gap,
        temporal_cold=(args.strategy == "temporal_cold"),
        ontology=args.ontology,
    )
    outdir = Path(args.outdir)
    ensure_dir(str(outdir))
    assignment_path = outdir / "assignments.csv"
    write_csv(str(assignment_path), assignments)
    manifest.update(
        {
            "version": args.version,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "assignment_file": str(assignment_path),
            "assignment_file_sha256": sha256_file(str(assignment_path)),
            "source_files": {},
        }
    )
    for label, path in (("associations", args.associations), ("entities", args.entities)):
        if path:
            manifest["source_files"][label] = {"path": str(path), "sha256": sha256_file(path)}
    write_json(str(outdir / "manifest.json"), manifest)

    if args.strategy in {"disease_heldout", "cancer_heldout", "degree_matched"}:
        entity_kind = "disease" if args.strategy in {"disease_heldout", "cancer_heldout"} else args.entity_type
        entity_rows = derive_entity_assignments(assignments, entity_kind)
        write_csv(str(outdir / "entity_assignments.csv"), entity_rows)

    print(json.dumps({
        "outdir": str(outdir),
        "strategy": args.strategy,
        "rows": len(assignments),
        "partition_counts": manifest["partition_counts"],
        "assignment_hash": manifest["assignment_hash"],
    }, indent=2))
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    assignments = read_csv(args.assignments)
    entities = _load_entities(args.entities)
    positive_pairs = None
    if args.positives:
        positive_pairs = {pair_key(row) for row in read_csv(args.positives) if str(row.get("label", "1")).strip() not in {"0", "false", "False"}}
    report = audit_assignments(
        assignments,
        strategy=args.strategy,
        entities=entities,
        entity_type=args.entity_type,
        ontology=args.ontology,
        cutoff=args.cutoff,
        gap=args.gap,
        min_test_positives=args.min_test_positives,
        min_test_diseases=args.min_test_diseases,
        degree_smd_threshold=args.degree_smd_threshold,
        positive_pairs=positive_pairs,
    )
    report.update(
        {
            "assignment_file": args.assignments,
            "assignment_sha256": sha256_file(args.assignments),
            "audited_at": datetime.now(timezone.utc).isoformat(),
        }
    )
    write_json(args.out, report)
    failures = [c for c in report["checks"] if c["status"] == "fail"]
    print(json.dumps({
        "passed": report["passed"],
        "failures": [{"id": c["id"], "details": c["details"]} for c in failures],
        "report": args.out,
    }, indent=2))
    return 0 if report["passed"] else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ncrna-bench", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    demo = sub.add_parser("demo", help="write synthetic smoke-test data")
    demo.add_argument("--outdir", default="data/demo")
    demo.add_argument("--seed", type=int, default=20261107)
    demo.set_defaults(func=cmd_demo)

    make = sub.add_parser("make-splits", help="generate a frozen split")
    make.add_argument("--associations", required=True)
    make.add_argument("--entities", default=None)
    make.add_argument("--strategy", choices=STRATEGIES, required=True)
    make.add_argument("--k", type=int, default=5)
    make.add_argument("--repeats", type=int, default=10)
    make.add_argument("--seed", type=int, default=20261107)
    make.add_argument("--entity-type", choices=["ncrna", "disease"], default="ncrna")
    make.add_argument("--ontology", choices=["mesh", "doid"], default="mesh")
    make.add_argument("--cutoffs", nargs="+", type=int, default=None)
    make.add_argument("--gap", type=int, default=2)
    make.add_argument("--outdir", required=True)
    make.add_argument("--version-tag", dest="version", default="v0.1")
    make.set_defaults(func=cmd_make_splits)

    audit = sub.add_parser("audit", help="run the leakage audit")
    audit.add_argument("--assignments", required=True)
    audit.add_argument("--entities", default=None)
    audit.add_argument("--strategy", choices=STRATEGIES, required=True)
    audit.add_argument("--entity-type", choices=["ncrna", "disease"], default="ncrna")
    audit.add_argument("--ontology", choices=["mesh", "doid"], default="mesh")
    audit.add_argument("--cutoff", type=int, default=None)
    audit.add_argument("--gap", type=int, default=2)
    audit.add_argument("--min-test-positives", type=int, default=50)
    audit.add_argument("--min-test-diseases", type=int, default=10)
    audit.add_argument("--degree-smd-threshold", type=float, default=0.10)
    audit.add_argument("--positives", default=None, help="CSV of the positive union for A14")
    audit.add_argument("--out", required=True)
    audit.set_defaults(func=cmd_audit)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
