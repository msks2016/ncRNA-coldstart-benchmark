#!/bin/bash
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
log=/tmp/full_grid.log
say(){ echo "[$(date +%H:%M:%S)] $*" >> $log; }
wait_files(){
  while :; do
    ok=1
    for pat in "$@"; do
      if ! compgen -G "$pat" > /dev/null; then ok=0; break; fi
    done
    [ $ok -eq 1 ] && break
    sleep 120
  done
}
try_run(){
  # try_run LABEL CMD...
  local label="$1"; shift
  local attempt=1
  while [ $attempt -le 3 ]; do
    if "$@" >> "$log" 2>&1; then
      say "OK $label (attempt $attempt)"
      return 0
    else
      say "FAIL $label attempt $attempt"
      attempt=$((attempt+1))
      sleep 30
    fi
  done
  say "GIVING UP $label"
  return 1
}
run_content(){
  local t="$1"; local s="$2"; local fold="$3"; local rep="$4"; local tag="$5"
  local f="data/processed/v1.1/${tag}.json"
  [ -f "$f" ] && return 0
  .venv/bin/python scripts/run_content_pilot.py --split "splits/v1.1/$s/assignments.csv" --model logistic --c 0.01 --ncrna-type "$t" --repeat "$rep" --fold "$fold" --out "$f"
}
say 'orchestrator v2 started'
# stage 1a: GraphSAGE seeds 13/14, five splits (3 attempts each)
for s in random family_miRNA degree_matched disease_closure temporal_2019; do
  for seed in 20261113 20261114; do
    f="data/processed/v1.1/r_graphsage_${s}_seed${seed}.csv"
    [ -f "$f" ] && continue
    try_run "GS $s seed $seed" bash -c "GS_SPLIT=$s GS_SEED=$seed Rscript scripts/run_graphsage_R.R > /tmp/gs_${s}_seed${seed}.log 2>&1"
  done
done
say 'GraphSAGE seeds done'
# stage 1b: type-specific content repeat 0
for t in miRNA lncRNA circRNA; do
  for s in random family_miRNA degree_matched disease_closure disease_heldout temporal_2019; do
    f="data/processed/v1.1/content_${t}_${s}.json"
    [ -f "$f" ] && continue
    try_run "content $t $s" run_content "$t" "$s" 0 0 "content_${t}_${s}"
  done
done
say 'content type-specific repeat 0 done'
# stage 2: content type-specific repeats 1-2
for t in miRNA lncRNA circRNA; do
  for s in random family_miRNA degree_matched disease_closure disease_heldout temporal_2019; do
    for rep in 1 2; do
      f="data/processed/v1.1/content_${t}_${s}_rep${rep}.json"
      [ -f "$f" ] && continue
      try_run "content $t $s rep$rep" run_content "$t" "$s" 0 "$rep" "content_${t}_${s}_rep${rep}"
    done
  done
done
say 'content type-specific repeats done'
# stage 3: content all-type repeats 1-2
for s in random family_miRNA degree_matched disease_closure disease_heldout temporal_2019; do
  for rep in 1 2; do
    f="data/processed/v1.1/content_alltype_${s}_rep${rep}.json"
    [ -f "$f" ] && continue
    try_run "content all $s rep$rep" run_content '' "$s" 0 "$rep" "content_alltype_${s}_rep${rep}"
  done
done
say 'content all-type repeats done'
# stage 4: GraphSAGE folds 1-4, three seeds, for disease_heldout and family_miRNA
for s in disease_heldout family_miRNA; do
  for fold in 1 2 3 4; do
    for seed in 20261112 20261113 20261114; do
      f="data/processed/v1.1/r_graphsage_${s}_fold${fold}_seed${seed}.csv"
      [ -f "$f" ] && continue
      try_run "GS $s fold$fold seed$seed" bash -c "GS_SPLIT=$s GS_FOLD=$fold GS_SEED=$seed Rscript scripts/run_graphsage_R.R > /tmp/gs_${s}_fold${fold}_seed${seed}.log 2>&1"
    done
  done
done
say 'GraphSAGE folds done'
# stage 5: content type-specific folds 1-4 for disease_heldout and family_miRNA
for t in miRNA lncRNA circRNA; do
  for s in disease_heldout family_miRNA; do
    for fold in 1 2 3 4; do
      f="data/processed/v1.1/content_${t}_${s}_fold${fold}.json"
      [ -f "$f" ] && continue
      try_run "content $t $s fold$fold" run_content "$t" "$s" "$fold" 0 "content_${t}_${s}_fold${fold}"
    done
  done
done
say 'content type-specific folds done'
# stage 6: content all-type folds 1-4
for s in disease_heldout family_miRNA; do
  for fold in 1 2 3 4; do
    f="data/processed/v1.1/content_alltype_${s}_fold${fold}.json"
    [ -f "$f" ] && continue
    try_run "content all $s fold$fold" run_content '' "$s" "$fold" 0 "content_alltype_${s}_fold${fold}"
  done
done
say 'content all-type folds done'
# stage 7: aggregate
.venv/bin/python scripts/aggregate_graphsage_seeds.py >> $log 2>&1
.venv/bin/python scripts/aggregate_content_types.py >> $log 2>&1
say 'FULL GRID COMPLETE'
