"""Per-system stats on judge internals: sub-hypothesis counts, context recall, answer length."""
import json
import sys
from statistics import mean

for runs_path, scores_path in (a.split(":") for a in sys.argv[1:]):
    runs = {(r["task_id"], r["run"]): r for r in map(json.loads, open(runs_path))}
    scores = [json.loads(l) for l in open(scores_path)]
    words = [len((runs[(s["task_id"], s["run"])]["hypothesis"] or "").split()) for s in scores]
    print(f"{scores[0]['system']}: words={mean(words):.0f}  n_gen_sub={mean(s.get('n_gen_sub', 0) for s in scores):.1f}  "
          f"n_gold_sub={mean(s.get('n_gold_sub', 0) for s in scores):.1f}  recall_context={mean(s.get('recall_context', 0) for s in scores):.2f}  "
          f"mean_accuracy={mean(s.get('mean_accuracy', 0) for s in scores):.2f}  hms={mean(s['hms'] for s in scores):.3f}")
