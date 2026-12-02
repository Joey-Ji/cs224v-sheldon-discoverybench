#!/bin/bash
# Wait until a SHELDON run dir has N predictions, then convert to results/<stem>.jsonl (run index = seed) and judge 3 passes.
# Usage: finish.sh <run-dir glob under results/sheldon_runs> <N tasks> <results stem> <run index> <subset>
set -u
PROJECT="/Users/joey/VScode/StanfordCS/CS 224V/project"; cd "$PROJECT"
D=$(ls -d results/sheldon_runs/$1 | head -1)
until [ -f "$D/predictions.jsonl" ] && [ "$(wc -l < "$D/predictions.jsonl")" -ge "$2" ]; do sleep 60; done
.venv/bin/python -I harness/sheldon_to_results.py "$D" "results/$3.jsonl" "$3" "$4"
harness/judge3.sh "$3" "$5"
