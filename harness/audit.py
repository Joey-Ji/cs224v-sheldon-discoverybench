"""Validity audit: can a standalone script reproduce each task's gold hypothesis from the task's own data?

Usage: python harness/audit.py <subset.jsonl> <out.jsonl> <scripts_dir> <work_root> [--parallel 4]
Same criteria as the main60 audit (results/validity/batch*.jsonl): `reproducible` when the direction and any
stated numbers come out within about 10% under a natural analysis; else `partially_reproducible` or
`not_reproducible`. A headless Claude Code (Sonnet 5.5) does the audit, sees the gold, and writes the script.
"""
import argparse
import json
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from run_agent import CLAUDE_CLEAN, REPO, VENV_PY, dataset_descriptions, parse_answer

PROMPT = """You are auditing a benchmark task. The task's dataset(s) are in ./data. Decide whether the benchmark's gold answer can be reproduced from this data by a natural analysis of the query.

Query: {query}

Gold answer: {gold}

Dataset descriptions (JSON):
{datasets}

Write ./check.py that loads the data and runs the most natural analysis for the query, then run it with {python} (pandas, numpy, scipy, statsmodels, scikit-learn available). Try at most 2 reasonable alternative specifications if the first disagrees. Work only inside the current directory.

Verdict:
- "reproducible": the gold's direction and every number it states come out within about 10%.
- "partially_reproducible": the direction holds but some stated numbers or claims do not.
- "not_reproducible": the direction or the main claim does not hold, or the data cannot support it.

When done, write ./audit.json containing exactly {{"verdict": "...", "natural_result": "<what your analysis found, with numbers>", "gold_claims_checked": ["<claim> ✓ or ✗ (<why>)", ...], "alt_specs_tried": <int>, "notes": "<short>"}}."""


def audit(task, args):
    meta = json.loads((REPO / task["metadata_path"]).read_text())
    wd = args.work_root / task["task_id"]
    shutil.rmtree(wd, ignore_errors=True)
    (wd / "data").mkdir(parents=True)
    for d in meta["datasets"]:
        shutil.copy(REPO / Path(task["metadata_path"]).parent / d["name"], wd / "data" / d["name"])
    prompt = PROMPT.format(query=task["query"], gold=task["gold_hypo"], datasets=dataset_descriptions(meta), python=VENV_PY)
    cmd = ["claude", "-p", prompt, "--output-format", "json", "--no-session-persistence", *CLAUDE_CLEAN,
           "--max-turns", "30", "--model", "claude-sonnet-5-5", "--effort", "medium",
           "--allowedTools", f"Bash({VENV_PY}:*)", "Bash(python:*)", "Bash(ls:*)", "Bash(head:*)", "Bash(wc:*)",
           "Read", "Write", "Edit", "Glob", "Grep", "--disallowedTools", "WebFetch", "WebSearch"]
    rec = {"task_id": task["task_id"]}
    try:
        out = json.loads(subprocess.run(cmd, cwd=wd, capture_output=True, text=True, timeout=1200).stdout)
        rec["cost_usd"] = out.get("total_cost_usd")
    except (subprocess.TimeoutExpired, json.JSONDecodeError):
        rec["cost_usd"] = None
    res = parse_answer((wd / "audit.json").read_text()) if (wd / "audit.json").exists() else None
    rec.update(res or {"verdict": "audit_failed"})
    if (wd / "check.py").exists():
        shutil.copy(wd / "check.py", args.scripts_dir / f"{task['task_id']}.py")
    return rec


def main():
    p = argparse.ArgumentParser()
    p.add_argument("subset"); p.add_argument("out"); p.add_argument("scripts_dir", type=Path); p.add_argument("work_root", type=Path)
    p.add_argument("--parallel", type=int, default=4)
    args = p.parse_args()
    args.scripts_dir.mkdir(parents=True, exist_ok=True)
    tasks = [json.loads(l) for l in open(args.subset)]
    done = {json.loads(l)["task_id"] for l in open(args.out)} if Path(args.out).exists() else set()
    todo = [t for t in tasks if t["task_id"] not in done]
    print(f"{len(todo)} to audit ({len(done)} done)", flush=True)
    with ThreadPoolExecutor(args.parallel) as ex, open(args.out, "a") as f:
        for rec in ex.map(lambda t: audit(t, args), todo):
            f.write(json.dumps(rec) + "\n"); f.flush()
            print(rec["task_id"], rec.get("verdict"), rec.get("cost_usd"), flush=True)


if __name__ == "__main__":
    main()
