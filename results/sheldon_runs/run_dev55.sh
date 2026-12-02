#!/bin/bash
# Step 2: 4 systems x 8 dev tasks x 1 run on Sonnet 5.5, each under its own list-price cap (total $39).
set -u
PROJECT="/Users/joey/VScode/StanfordCS/CS 224V/project"
cd "$PROJECT"
R="$PROJECT/results/sheldon_runs/dev55"; L="$PROJECT/results/sheldon_runs/logs"; W="${WORK_ROOT:?set WORK_ROOT outside the repo}"
mkdir -p "$R"
TASKS=$(python3 -I -c "import json;print(','.join(json.load(open('subsets/split_valid.json'))['dev']))")
G="python3 harness/budget_guard.py"
NOENV="env -u OPENAI_API_KEY -u OPENAI_BASE_URL -u ANTHROPIC_API_KEY"
SH="--seed 0 --no-cache -j 4 --rounds 2 --max-calls 120 --max-seconds 3600 -p prior=true -p concise_final=true"

$G --cap 3 --watch results/nodatasonnet55.dev.jsonl -- $NOENV python3 harness/run_agent.py --system nodata --model claude-sonnet-5-5 \
  --subset subsets/valid_dev.jsonl --runs 1 --parallel 4 --work-root "$W" --tag sonnet55.dev > "$L/dev55_nodata.log" 2>&1 &
$G --cap 12 --watch results/claudesonnet55.dev.jsonl -- $NOENV python3 harness/run_agent.py --system claude --model claude-sonnet-5-5 --effort medium \
  --subset subsets/valid_dev.jsonl --runs 1 --parallel 4 --work-root "$W" --tag sonnet55.dev > "$L/dev55_claude.log" 2>&1 &
$G --cap 12 --watch "$R/*cs224v-current-dev55*/traces/*.jsonl" -- $NOENV SHELDON_RUNS="$R" bash -c "cd sheldon && .venv/bin/sheldon run \
  -c configs/experiments/cs224v_db_session_claudecode.yaml -s main60 --task '$TASKS' $SH --tag cs224v-current-dev55" > "$L/dev55_current.log" 2>&1 &
$G --cap 12 --watch "$R/*cs224v-stateful-v1-dev55*/traces/*.jsonl" -- $NOENV SHELDON_RUNS="$R" PYTHONPATH="$PROJECT/sheldon_stateful" bash -c "cd sheldon_stateful && ../sheldon/.venv/bin/python -m sheldon.cli run \
  -c configs/experiments/cs224v_db_session_claudecode_stateful.yaml -s main60 --task '$TASKS' $SH --tag cs224v-stateful-v1-dev55" > "$L/dev55_stateful.log" 2>&1 &
wait
echo all done
