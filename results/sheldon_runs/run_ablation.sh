#!/bin/bash
# Ablation of Stateful SHELDON on the same 24 test tasks x 3 seeds as run_test55.sh: shared workspace only, and pick step only
# (finalize_pick also carries the directional answer prompt). Same code (sheldon_stateful), config, budget and model as the
# stateful-v2 arm; only the two flags differ. Each arm is converted, rewritten with condense v3, and judged 3 passes (raw and v3).
set -u
PROJECT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$PROJECT"
R="$PROJECT/results/sheldon_runs/test55"; L="$PROJECT/results/sheldon_runs/logs"; W="${WORK_ROOT:?set WORK_ROOT outside the repo}"
mkdir -p "$R" "$L"
TASKS=$(python3 -I -c "import json;print(','.join(json.load(open('subsets/split_valid.json'))['test']))")
S=subsets/valid_test.jsonl
G="python3 harness/budget_guard.py"
NOENV="env -u OPENAI_API_KEY -u OPENAI_BASE_URL -u ANTHROPIC_API_KEY"
SH="--no-cache -j 4 --rounds 2 --max-calls 120 --max-seconds 3600 -p prior=true -p concise_final=true"
CFG=configs/experiments/cs224v_db_session_claudecode_stateful.yaml

arm() {  # $1 tag stem, $2 results stem, $3 flag params
  for SEED in 0 1 2; do
    TAG="$1-s$SEED"
    PYTHONPATH="$PROJECT/sheldon_stateful" SHELDON_RUNS="$R" bash -c "cd sheldon_stateful && ../sheldon/.venv/bin/python -m sheldon.cli run -c $CFG -s main60 --task '$TASKS' --seed $SEED $SH $3 --tag $TAG" || exit $?
    .venv/bin/python -I harness/sheldon_to_results.py "$(ls -d "$R"/*__"$TAG"__*)" "results/$2.jsonl" "$2" $SEED
  done
  .venv/bin/python harness/condense.py "results/$2.jsonl" "results/$2.v3.jsonl" "$W/condense/$2" claude-sonnet-5-5 v3
  harness/judge3.sh "$2" $S 3 & harness/judge3.sh "$2.v3" $S 3 &
  wait
}
export -f arm; export R TASKS SH PROJECT S CFG W

$G --cap 100 --watch "$R/*cs224v-abl-ws-test55*/traces/*.jsonl" -- $NOENV bash -c "arm cs224v-abl-ws-test55 sheldon.ablws55.test '-p stateful_workspace=true -p finalize_pick=false'" > "$L/test55_abl_ws.log" 2>&1 &
$G --cap 100 --watch "$R/*cs224v-abl-pick-test55*/traces/*.jsonl" -- $NOENV bash -c "arm cs224v-abl-pick-test55 sheldon.ablpick55.test '-p stateful_workspace=false -p finalize_pick=true'" > "$L/test55_abl_pick.log" 2>&1 &
wait
echo all done
