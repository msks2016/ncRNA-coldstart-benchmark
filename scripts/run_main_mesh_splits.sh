#!/usr/bin/env bash
set -euo pipefail

# Main MeSH splits + DOID sensitivity on the v1 tier tables.
# These are 1-repeat exploratory runs; the final freeze will use 10 repeats.

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH=src
PY=".venv/bin/python"
OUT="splits/main_mesh"
DOUT="splits/sensitivity_doid"
rm -rf "$OUT" "$DOUT"
mkdir -p "$OUT" "$DOUT"

run () {
  local name="$1"; local assoc="$2"; local entities="$3"; local strategy="$4"; shift 4
  local audit_args="$1"; shift
  local outdir="$1"; shift
  $PY -m ncrna_bench.cli make-splits --associations "$assoc" --entities "$entities" --strategy "$strategy" --outdir "$outdir/$name" "$@"
  # shellcheck disable=SC2086
  $PY -m ncrna_bench.cli audit --assignments "$outdir/$name/assignments.csv" --entities "$entities" --strategy "$strategy" --min-test-positives 1 --min-test-diseases 10 $audit_args --out "$outdir/$name/audit.json"
}

MESH_A="data/processed/associations_mesh_main_v1.csv"
MESH_E="data/processed/entities_mesh_main_v1.csv"

$PY scripts/split_by_type.py
DOID_A="data/processed/associations_doid_main_v1.csv"
DOID_E="data/processed/entities_doid_main_v1.csv"
STRICT_A="data/processed/associations_doid_strict_main_v1.csv"
STRICT_E="data/processed/entities_doid_strict_main_v1.csv"

run disease_closure "$MESH_A" "$MESH_E" disease_closure_heldout "--ontology mesh" "$OUT" --ontology mesh --k 5 --repeats 1 --seed 20261107
run disease_heldout "$MESH_A" "$MESH_E" disease_heldout "" "$OUT" --k 5 --repeats 1 --seed 20261107
run degree_matched "$MESH_A" "$MESH_E" degree_matched "--entity-type ncrna" "$OUT" --entity-type ncrna --k 5 --repeats 1 --seed 20261107
run temporal_2019 "$MESH_A" "$MESH_E" temporal "--cutoff 2019 --gap 1" "$OUT" --cutoffs 2019 --gap 1 --seed 20261107
run temporal_2020 "$MESH_A" "$MESH_E" temporal "--cutoff 2020 --gap 1" "$OUT" --cutoffs 2020 --gap 1 --seed 20261107
run temporal_2021 "$MESH_A" "$MESH_E" temporal "--cutoff 2021 --gap 1" "$OUT" --cutoffs 2021 --gap 1 --seed 20261107
run random "$MESH_A" "$MESH_E" random "" "$OUT" --repeats 1 --seed 20261107
run family_miRNA data/processed/associations_mesh_miRNA_main_v1.csv data/processed/entities_mesh_miRNA_main_v1.csv family_heldout "" "$OUT" --k 5 --repeats 1 --seed 20261107
run disease_closure "$DOID_A" "$DOID_E" disease_closure_heldout "--ontology doid" "$DOUT" --ontology doid --k 5 --repeats 1 --seed 20261107
run disease_closure_strict "$STRICT_A" "$STRICT_E" disease_closure_heldout "--ontology doid" "$DOUT" --ontology doid --k 5 --repeats 1 --seed 20261107

echo "Main MeSH and DOID sensitivity splits complete."
