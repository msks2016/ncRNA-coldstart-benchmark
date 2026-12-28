#!/usr/bin/env bash
set -euo pipefail

# Exploratory real-data splits. Not frozen; used to check feasibility and
# leakage before the full repeated-partition run.

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

export PYTHONPATH=src
PY=".venv/bin/python"
OUT="splits/exploratory"
rm -rf "$OUT"
mkdir -p "$OUT"

run_split () {
  local name="$1"; local strategy="$2"; shift 2
  local audit_args="$1"; shift
  $PY -m ncrna_bench.cli make-splits \
    --associations data/processed/associations_v0.csv \
    --entities data/processed/entities_v0.csv \
    --outdir "$OUT/$name" "$@"
  # shellcheck disable=SC2086
  $PY -m ncrna_bench.cli audit \
    --assignments "$OUT/$name/assignments.csv" \
    --entities data/processed/entities_v0.csv \
    --strategy "$strategy" \
    --min-test-positives 1 --min-test-diseases 10 \
    $audit_args \
    --out "$OUT/$name/audit.json"
}

run_split disease_heldout disease_heldout "" --strategy disease_heldout --k 5 --repeats 1 --seed 20261107
run_split cancer_heldout cancer_heldout "" --strategy cancer_heldout --k 5 --repeats 1 --seed 20261107
run_split degree_matched degree_matched "--entity-type ncrna" --strategy degree_matched --entity-type ncrna --k 5 --repeats 1 --seed 20261107
run_split temporal_2020 temporal "--cutoff 2020 --gap 1" --strategy temporal --cutoffs 2020 --gap 1 --seed 20261107
run_split random random "" --strategy random --repeats 1 --seed 20261107

echo "Exploratory splits complete: $OUT"
