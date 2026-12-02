#!/bin/bash
# SHELDON current (session + prior + one-claim), Claude Code subscription backend, 32 valid tasks x 3 seeds, raised budget.
set -u
PROJECT="/Users/joey/VScode/StanfordCS/CS 224V/project"
TASKS=$(python3 -I -c "import json;print(','.join(json.loads(l)['task_id'] for l in open('$PROJECT/subsets/valid.jsonl')))")
cd "$PROJECT/sheldon"
for SEED in 0 1 2; do
  env -u OPENAI_API_KEY -u OPENAI_BASE_URL -u ANTHROPIC_API_KEY SHELDON_RUNS="$PROJECT/results/sheldon_runs" \
    .venv/bin/sheldon run -c configs/experiments/cs224v_db_session_claudecode.yaml -s main60 --task "$TASKS" \
    --seed $SEED --no-cache -j 6 --max-calls 300 --max-seconds 7200 \
    -p prior=true -p concise_final=true --tag cs224v-current-valid-s$SEED \
    > "$PROJECT/results/sheldon_runs/logs/current_s$SEED.log" 2>&1
done
