#!/usr/bin/env bash
# Pilot: Llama 3.1 8B Instruct x ARC-Challenge. Run from the repo root on a GPU node.
set -euo pipefail
CFG=${1:-configs/pilot_llama8b_arc.yaml}

crp screen       --config "$CFG"
crp trajectories --config "$CFG"
crp events       --config "$CFG"
crp validate     --config "$CFG"   # Early Stopping Point 1: read validation_report.json + manipulation_examples.md

echo
echo ">>> Before replay: annotate runs/<run>/events_audit.csv (argument_valid, exclude) and framing_review.csv."
echo ">>> Then run:  crp replay --config $CFG --require-audit && crp analyze --config $CFG"
