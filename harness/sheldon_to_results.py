"""Convert a SHELDON run directory's predictions.jsonl into run records for judge.py.

Usage: python harness/sheldon_to_results.py <sheldon_run_dir> <out.jsonl> <system_name> [run_index]
Appends one record per task; cost_usd is SHELDON's own estimate from token counts.
"""
import json
import sys
from pathlib import Path

run_dir, out_path, system = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
run_idx = int(sys.argv[4]) if len(sys.argv) > 4 else 0

with open(out_path, "a") as f:
    for line in open(run_dir / "predictions.jsonl"):
        p = json.loads(line)
        answer = p.get("answer") if isinstance(p.get("answer"), dict) else {"hypothesis": p.get("answer")}
        usage = p.get("usage") or {}
        f.write(json.dumps({
            "system": system, "task_id": p["task_id"], "run": run_idx, "rc": "error" if p.get("error") else 0,
            "duration_s": p.get("wall_s"), "cost_usd": usage.get("cost_usd"), "usage": usage,
            "rounds": p.get("rounds"), "error": p.get("error"),
            "hypothesis": answer.get("hypothesis"), "workflow": answer.get("workflow"),
        }) + "\n")
print(f"appended {sum(1 for _ in open(run_dir / 'predictions.jsonl'))} records to {out_path}")
