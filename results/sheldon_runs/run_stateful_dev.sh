#!/bin/bash
# Stateful SHELDON v1 on the 8 dev tasks, seeds given as args (default 0), Claude Code subscription backend, raised budget.
set -u
PROJECT="/Users/joey/VScode/StanfordCS/CS 224V/project"
TASKS=$(python3 -I -c "import json;print(','.join(json.load(open('$PROJECT/subsets/split_valid.json'))['dev']))")
cd "$PROJECT/sheldon_stateful"
for SEED in ${@:-0}; do
env -u OPENAI_API_KEY -u OPENAI_BASE_URL -u ANTHROPIC_API_KEY PYTHONPATH="$PWD" SHELDON_RUNS="$PROJECT/results/sheldon_runs" \
  ../sheldon/.venv/bin/python -m sheldon.cli run -c configs/experiments/cs224v_db_session_claudecode_stateful.yaml -s main60 --task "$TASKS" \
  --seed $SEED --no-cache -j 3 --max-calls 300 --max-seconds 7200 --tag cs224v-stateful-v1-dev-s$SEED \
  > "$PROJECT/results/sheldon_runs/logs/stateful_dev_s$SEED.log" 2>&1
done
