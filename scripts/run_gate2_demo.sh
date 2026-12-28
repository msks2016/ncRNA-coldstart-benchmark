#!/usr/bin/env bash
set -euo pipefail

# End-to-end Gate 2 smoke test on synthetic data.
# Real Gate 2 runs must use the frozen harmonized data, not this demo.

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

export PYTHONPATH=src
PYTHON="${PYTHON:-python3}"

$PYTHON -m ncrna_bench.cli demo --outdir data/demo

run_split () {
  local name="$1"; shift
  local audit_args="$1"; shift
  $PYTHON -m ncrna_bench.cli make-splits \
    --associations data/demo/associations.csv \
    --entities data/demo/entities.csv \
    --outdir "splits/demo/$name" "$@"
  # shellcheck disable=SC2086
  $PYTHON -m ncrna_bench.cli audit \
    --assignments "splits/demo/$name/assignments.csv" \
    --entities data/demo/entities.csv \
    --strategy "$name" \
    --min-test-positives 3 --min-test-diseases 2 \
    $audit_args \
    --out "splits/demo/$name/audit.json"
}

run_split disease_heldout "" --strategy disease_heldout --k 4 --repeats 2
run_split family_heldout "" --strategy family_heldout --k 4 --repeats 2
run_split cancer_heldout "" --strategy cancer_heldout --k 3 --repeats 2
run_split degree_matched "--entity-type ncrna" --strategy degree_matched --k 4 --repeats 2
run_split temporal "--cutoff 2016 --gap 2" --strategy temporal --cutoffs 2016 --gap 2
run_split random "" --strategy random --repeats 2

echo "Gate 2 demo complete. Check splits/demo/*/audit.json"
