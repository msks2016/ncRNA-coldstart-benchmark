#!/usr/bin/env bash
set -euo pipefail

# v1.1 10-repeat split freeze.
# Run after blocker decisions are applied and v1 tables/entities exist.

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH=src
PY=".venv/bin/python"
OUT="splits/v1.1"
rm -rf "$OUT"
mkdir -p "$OUT"

run () {
  local name="$1"; local assoc="$2"; local entities="$3"; local strategy="$4"; shift 4
  local audit_args="$1"; shift
  local outdir="$1"; shift
  $PY -m ncrna_bench.cli make-splits --associations "$assoc" --entities "$entities" --strategy "$strategy" --outdir "$outdir/$name" "$@"
}

# Audits are run per repeat by scripts/audit_v11_splits.py to avoid loading
# multi-million-row assignment files into memory at once.

MESH_A="data/processed/v1.1/associations_mesh_main_v1.csv"
MESH_E="data/processed/v1.1/entities_mesh_main_v1.csv"
DOID_A="data/processed/v1.1/associations_doid_main_v1.csv"
DOID_E="data/processed/v1.1/entities_doid_main_v1.csv"
STRICT_A="data/processed/v1.1/associations_doid_strict_main_v1.csv"
STRICT_E="data/processed/v1.1/entities_doid_strict_main_v1.csv"

# Main MeSH tier, 10 partition repeats.
run disease_closure "$MESH_A" "$MESH_E" disease_closure_heldout "--ontology mesh" "$OUT" --ontology mesh --k 5 --repeats 10 --seed 20261107
run disease_heldout "$MESH_A" "$MESH_E" disease_heldout "" "$OUT" --k 5 --repeats 10 --seed 20261107
run degree_matched "$MESH_A" "$MESH_E" degree_matched "--entity-type ncrna" "$OUT" --entity-type ncrna --k 5 --repeats 10 --seed 20261107
run random "$MESH_A" "$MESH_E" random "" "$OUT" --repeats 10 --seed 20261107
run family_miRNA data/processed/v1.1/associations_mesh_miRNA_main_v1.csv data/processed/v1.1/entities_mesh_miRNA_main_v1.csv family_heldout "" "$OUT" --k 5 --repeats 10 --seed 20261107
run temporal_2019 "$MESH_A" "$MESH_E" temporal "--cutoff 2019 --gap 1" "$OUT" --cutoffs 2019 --gap 1 --repeats 1 --seed 20261107
run temporal_2020 "$MESH_A" "$MESH_E" temporal "--cutoff 2020 --gap 1" "$OUT" --cutoffs 2020 --gap 1 --repeats 1 --seed 20261107
run temporal_2021 "$MESH_A" "$MESH_E" temporal "--cutoff 2021 --gap 1" "$OUT" --cutoffs 2021 --gap 1 --repeats 1 --seed 20261107

# DOID sensitivity, 10 repeats.
run doid_disease_closure "$DOID_A" "$DOID_E" disease_closure_heldout "--ontology doid" "$OUT" --ontology doid --k 5 --repeats 10 --seed 20261107
run doid_disease_closure_strict "$STRICT_A" "$STRICT_E" disease_closure_heldout "--ontology doid" "$OUT" --ontology doid --k 5 --repeats 10 --seed 20261107
run doid_cancer_heldout "$DOID_A" "$DOID_E" cancer_heldout "" "$OUT" --k 5 --repeats 10 --seed 20261107

echo "v1.1 split generation complete; running per-repeat audits."
$PY scripts/audit_v11_splits.py
