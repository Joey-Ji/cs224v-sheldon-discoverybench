"""Extract every hypothesis SHELDON held (kept or shelved) from a run's traces, as judge.py run records.

Usage: python harness/sheldon_candidates.py <sheldon_run_dir> <out.jsonl> <system_name>
One record per (task, hypothesis); `run` is the candidate's index, `candidate` its SHELDON id.
The candidate's rationale stands in for the workflow, since SHELDON writes a workflow only for the final answer.
"""
import json
import sys
from pathlib import Path

run_dir, out_path, system = Path(sys.argv[1]), sys.argv[2], sys.argv[3]

n = 0
with open(out_path, "w") as f:
    for trace in sorted((run_dir / "traces").glob("*.jsonl")):
        final = None
        for line in open(trace):
            e = json.loads(line)
            if e.get("kind") == "sheldon.final":
                final = e
        if final is None:
            continue
        for i, h in enumerate(final["hypotheses"]):
            f.write(json.dumps({
                "system": system, "task_id": trace.stem, "run": i, "candidate": h["id"],
                "status": h.get("status"), "hypothesis": h["statement"], "workflow": h.get("rationale"),
            }) + "\n")
            n += 1
print(f"wrote {n} candidates to {out_path}")
