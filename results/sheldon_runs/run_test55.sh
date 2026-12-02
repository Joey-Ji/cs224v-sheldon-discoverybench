#!/bin/bash
# Step 4: 24 test tasks x 3 runs on Sonnet 5.5: no-data, Claude Code, current SHELDON, stateful v2. One list-price cap per system
# (SHELDON caps cover all 3 seeds, run in order, so a stop leaves whole seeds). Each SHELDON seed is converted and judged (1 pass) as it ends.
set -u
PROJECT="/Users/joey/VScode/StanfordCS/CS 224V/project"
cd "$PROJECT"
R="$PROJECT/results/sheldon_runs/test55"; L="$PROJECT/results/sheldon_runs/logs"; W="${WORK_ROOT:?set WORK_ROOT outside the repo}"
mkdir -p "$R"
TASKS=$(python3 -I -c "import json;print(','.join(json.load(open('subsets/split_valid.json'))['test']))")
S=subsets/valid_test.jsonl
G="python3 harness/budget_guard.py"
NOENV="env -u OPENAI_API_KEY -u OPENAI_BASE_URL -u ANTHROPIC_API_KEY"
SH="--no-cache -j 4 --rounds 2 --max-calls 120 --max-seconds 3600 -p prior=true -p concise_final=true"

sheldon_seeds() {  # $1 repo dir, $2 config, $3 tag stem, $4 results stem
  for SEED in 0 1 2; do
    TAG="$3-s$SEED"
    PYTHONPATH="$PROJECT/$1" SHELDON_RUNS="$R" bash -c "cd $1 && ../sheldon/.venv/bin/python -m sheldon.cli run -c $2 -s main60 --task '$TASKS' --seed $SEED $SH --tag $TAG" || exit $?
    .venv/bin/python -I harness/sheldon_to_results.py "$(ls -d "$R"/*__"$TAG"__*)" "results/$4.jsonl" "$4" $SEED
    harness/judge3.sh "$4" $S
  done
}
export -f sheldon_seeds; export R TASKS SH PROJECT S

$G --cap 3 --watch results/nodatasonnet55.test.jsonl -- $NOENV bash -c "python3 harness/run_agent.py --system nodata --model claude-sonnet-5-5 \
  --subset $S --runs 3 --parallel 4 --work-root '$W' --tag sonnet55.test && harness/judge3.sh nodatasonnet55.test $S" > "$L/test55_nodata.log" 2>&1 &
$G --cap 10 --watch results/claudesonnet55.test.jsonl -- $NOENV bash -c "python3 harness/run_agent.py --system claude --model claude-sonnet-5-5 --effort medium \
  --subset $S --runs 3 --parallel 4 --work-root '$W' --tag sonnet55.test && harness/judge3.sh claudesonnet55.test $S" > "$L/test55_claude.log" 2>&1 &
$G --cap 120 --watch "$R/*cs224v-current-test55*/traces/*.jsonl" -- $NOENV bash -c "sheldon_seeds sheldon configs/experiments/cs224v_db_session_claudecode.yaml cs224v-current-test55 sheldon.current55.test" > "$L/test55_current.log" 2>&1 &
$G --cap 120 --watch "$R/*cs224v-stateful-v2-test55*/traces/*.jsonl" -- $NOENV bash -c "sheldon_seeds sheldon_stateful configs/experiments/cs224v_db_session_claudecode_stateful.yaml cs224v-stateful-v2-test55 sheldon.stateful55v2.test" > "$L/test55_stateful.log" 2>&1 &
wait
echo all done
