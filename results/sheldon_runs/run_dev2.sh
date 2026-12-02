#!/bin/bash
# Phase B: current SHELDON (1 run) and Claude Code (1 run) on the 22 audited dev2 tasks, Sonnet 5.5, then
# the answer-as-asked rewrite (condense v3) for both and 3 judge passes on original and rewritten answers.
set -u
PROJECT="/Users/joey/VScode/StanfordCS/CS 224V/project"; cd "$PROJECT"
R="$PROJECT/results/sheldon_runs/dev2"; L="$PROJECT/results/sheldon_runs/logs"; W="${WORK_ROOT:?set WORK_ROOT outside the repo}"
mkdir -p "$R"
S=subsets/dev2.jsonl
TASKS=$(python3 -I -c "import json;print(','.join(json.loads(l)['task_id'] for l in open('$S')))")
G="python3 harness/budget_guard.py"
NOENV="env -u OPENAI_API_KEY -u OPENAI_BASE_URL -u ANTHROPIC_API_KEY"
$G --cap 5 --watch results/claudesonnet55.dev2.jsonl -- $NOENV python3 harness/run_agent.py --system claude --model claude-sonnet-5-5 --effort medium \
  --subset $S --runs 1 --parallel 4 --work-root "$W/cc" --tag sonnet55.dev2 > "$L/dev2_claude.log" 2>&1 &
$G --cap 40 --watch "$R/*cs224v-current-dev2*/traces/*.jsonl" -- $NOENV SHELDON_RUNS="$R" bash -c "cd sheldon && .venv/bin/sheldon run \
  -c configs/experiments/cs224v_db_session_claudecode.yaml -s test --task '$TASKS' --seed 0 --no-cache -j 4 --rounds 2 --max-calls 120 \
  --max-seconds 3600 -p prior=true -p concise_final=true --tag cs224v-current-dev2" > "$L/dev2_current.log" 2>&1 &
wait
.venv/bin/python -I harness/sheldon_to_results.py "$(ls -d "$R"/*cs224v-current-dev2*)" results/sheldon.current55.dev2.jsonl sheldon.current55.dev2 0
for st in claudesonnet55.dev2 sheldon.current55.dev2; do
  $NOENV .venv/bin/python harness/condense.py results/$st.jsonl results/$st.v3.jsonl "$W/condense/$st" claude-sonnet-5-5 v3
  harness/judge3.sh $st $S 3 & harness/judge3.sh $st.v3 $S 3 &
done
wait
echo phase-b-done
