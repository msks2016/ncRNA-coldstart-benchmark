#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p exports
tar -czf exports/coldstart_splits_v1.tar.gz \
  splits/v1.0 \
  data/interim/disease_mapping_v1.0.csv \
  data/curation/cancer_label_v1.0.csv \
  data/curation/v1_blockers_decisions.json \
  data/curation/v1_blockers_decision_sheet.csv \
  docs/review_965_report.md \
  docs/negative_policy_confirmation.md \
  docs/resolve_17_blockers.md \
  docs/v1_freeze_report.md \
  docs/analysis_plan_v1.md \
  docs/analysis_plan_v1.sha256 \
  docs/canary_protocol_v1.md \
  docs/canary_protocol_v1.sha256 \
  docs/tail_curation_plan.md \
  docs/double_curation_plan.md \
  docs/reproducibility.md \
  docs/precision_wording.md \
  docs/canary_results_v1.md \
  docs/pre_model_status.md \
  data/curation/tail_sample_200_v1.csv \
  data/curation/mapped_double_curation_757.csv \
  data/curation/precision_99_human_review.csv \
  data/curation/cancer_label_flags_v1.csv \
  data/processed/RAW_INPUT_VERIFICATION.json \
  data/processed/precision_99_human_summary.json \
  data/processed/double_curation_757_summary.json \
  data/processed/HASH_VERIFICATION_v1.json \
  data/processed/v1.0/canary \
  scripts/verify_raw_inputs.py \
  scripts/canary_global_ranking_v1.py \
  scripts/build_v1_canary_controls.py
shasum -a 256 exports/coldstart_splits_v1.tar.gz > exports/coldstart_splits_v1.tar.gz.sha256
cat exports/coldstart_splits_v1.tar.gz.sha256
