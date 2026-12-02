#!/bin/bash
# Judge a results file 3 times (pass 1 in results/, passes 2-3 under results/judgepasses/p2,p3), matching multipass_report.py's layout.
# Usage: harness/judge3.sh <results stem, e.g. nodata.sonnet46.valid> <subset jsonl> [passes, default 1]
set -eu
PROJECT="/Users/joey/VScode/StanfordCS/CS 224V/project"; cd "$PROJECT"
STEM=$1; SUBSET=$2; PASSES=${3:-1}; MODEL=claude-sonnet-5-5
WORK=/private/tmp/claude-501/-Users-joey-VScode-StanfordCS-CS-224V-project/f13c3900-94d7-4178-9710-854de3877e9a/scratchpad/nov21/judgework
for P in $(seq 1 $PASSES); do
  if [ $P = 1 ]; then R=results/$STEM.jsonl; else mkdir -p results/judgepasses/p$P; cp results/$STEM.jsonl results/judgepasses/p$P/$STEM.jsonl; R=results/judgepasses/p$P/$STEM.jsonl; fi
  env -u OPENAI_API_KEY -u OPENAI_BASE_URL -u ANTHROPIC_API_KEY .venv/bin/python harness/judge.py --results "$R" --subset "$SUBSET" --backend claude --model $MODEL --work-root "$WORK/$STEM.p$P" --parallel 8 > results/sheldon_runs/logs/judge_$STEM.p$P.log 2>&1 &
done
wait
echo done
