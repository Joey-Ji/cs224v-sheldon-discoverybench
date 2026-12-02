#!/bin/bash
# Step 3: current (tool-call retry) and stateful v2 (pick by contrast, direction first) on the 8 dev tasks, Sonnet 5.5, $14 cap each.
set -u
PROJECT="/Users/joey/VScode/StanfordCS/CS 224V/project"
cd "$PROJECT"
R="$PROJECT/results/sheldon_runs/dev55"; L="$PROJECT/results/sheldon_runs/logs"; W="${WORK_ROOT:?set WORK_ROOT outside the repo}"
mkdir -p "$R"
TASKS=$(python3 -I -c "import json;print(','.join(json.load(open('subsets/split_valid.json'))['dev']))")
G="python3 harness/budget_guard.py"
NOENV="env -u OPENAI_API_KEY -u OPENAI_BASE_URL -u ANTHROPIC_API_KEY"
SH="--seed 0 --no-cache -j 4 --rounds 2 --max-calls 120 --max-seconds 3600 -p prior=true -p concise_final=true"

$G --cap 14 --watch "$R/*cs224v-current-dev55b*/traces/*.jsonl" -- $NOENV SHELDON_RUNS="$R" bash -c "cd sheldon && .venv/bin/sheldon run \
  -c configs/experiments/cs224v_db_session_claudecode.yaml -s main60 --task '$TASKS' $SH --tag cs224v-current-dev55b" > "$L/dev55b_current.log" 2>&1 &
$G --cap 14 --watch "$R/*cs224v-stateful-v2-dev55*/traces/*.jsonl" -- $NOENV SHELDON_RUNS="$R" PYTHONPATH="$PROJECT/sheldon_stateful" bash -c "cd sheldon_stateful && ../sheldon/.venv/bin/python -m sheldon.cli run \
  -c configs/experiments/cs224v_db_session_claudecode_stateful.yaml -s main60 --task '$TASKS' $SH --tag cs224v-stateful-v2-dev55" > "$L/dev55b_stateful.log" 2>&1 &
wait
echo all done
