"""Run a headless agent on DiscoveryBench tasks, n times each.

Usage: python harness/run_agent.py --system {claude,codex,nodata} --subset subsets/pilot10.jsonl
       --runs 2 --work-root <dir outside the repo> [--model M] [--parallel 4]

Each run gets a fresh workdir holding only the task's data files and prompt, outside
the project tree so the agent cannot reach the answer key. Results append to
results/<system>.jsonl; finished (task, run) pairs are skipped on rerun.
"""
import argparse
import json
import os
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
REPO = PROJECT / "discoverybench"
VENV_PY = PROJECT / ".venv" / "bin" / "python"

PROMPT = """You are a data scientist. The dataset(s) for this task are in ./data. Analyze the data to answer the research query below.

Query: {query}

Dataset descriptions (JSON):
{datasets}

Answer with one scientific hypothesis that is supported by your analysis of the data. State its context (the population or conditions under which it holds), the variables involved, and the relationship between them (direction, form, and magnitude where relevant).

Use Python for the analysis. An interpreter with pandas, numpy, scipy, statsmodels and scikit-learn is at {python}. Work only inside the current directory.

When done, write ./answer.json containing exactly {{"hypothesis": "<your hypothesis>", "workflow": "<a short description of the analysis steps you ran>"}}."""

NODATA_PROMPT = """You are a data scientist. You cannot access the data. Based only on the dataset descriptions below, give your best guess at the hypothesis an analysis of the data would support for this research query.

Query: {query}

Dataset descriptions (JSON):
{datasets}

State the context, the variables involved, and the relationship between them. Reply with only a JSON object: {{"hypothesis": "<your hypothesis>", "workflow": "none"}}."""


def dataset_descriptions(meta):
    return json.dumps([
        {"file": d["name"], "description": d["description"],
         "columns": [{"name": c["name"], "description": c["description"]} for c in d["columns"]["raw"]]}
        for d in meta["datasets"]
    ], indent=1)


# --safe-mode drops the user's CLAUDE.md, skills, plugins, hooks and MCP servers but keeps
# subscription auth; the user's output style survives it, so reset that explicitly.
# Same CLI settings as SHELDON's claude_code backend (outputStyle default, thinking not forced on).
CLAUDE_CLEAN = ["--safe-mode", "--settings", '{"outputStyle":"default","alwaysThinkingEnabled":false}']


def parse_answer(text):
    text = (text or "").strip()
    start, end = text.find("{"), text.rfind("}")
    if start < 0:
        return None
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None


def run_one(args, task, run_idx):
    meta = json.loads((REPO / task["metadata_path"]).read_text())
    wd = args.work_root / args.system / task["task_id"] / f"run{run_idx}"
    if wd.exists():
        shutil.rmtree(wd)
    (wd / "data").mkdir(parents=True)
    if args.system != "nodata":
        for d in meta["datasets"]:
            shutil.copy(REPO / Path(task["metadata_path"]).parent / d["name"], wd / "data" / d["name"])
    template = NODATA_PROMPT if args.system == "nodata" else PROMPT
    prompt = template.format(query=task["query"], datasets=dataset_descriptions(meta), python=VENV_PY)
    (wd / "PROMPT.md").write_text(prompt)

    if args.system in ("claude", "nodata"):
        cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", "--no-session-persistence",
               *CLAUDE_CLEAN, "--max-turns", str(args.max_turns)]
        if args.system == "claude":
            # Shell limited to the analysis interpreter and read-only listing; no web tools.
            cmd += ["--allowedTools", f"Bash({VENV_PY}:*)", "Bash(python:*)", "Bash(ls:*)", "Bash(head:*)",
                    "Bash(wc:*)", "Read", "Write", "Edit", "Glob", "Grep",
                    "--disallowedTools", "WebFetch", "WebSearch"]
        else:
            cmd += ["--tools", ""]
        if args.model:
            cmd += ["--model", args.model]
        if args.effort:
            cmd += ["--effort", args.effort]
        env = dict(os.environ)
    else:
        cmd = ["codex", "exec", "--json", "--skip-git-repo-check", "--ephemeral", "--ignore-user-config",
               "-c", "project_doc_max_bytes=0", "-C", str(wd), "--sandbox", "workspace-write",
               "-o", str(wd / "last_message.txt")]
        if args.model:
            cmd += ["-m", args.model]
        cmd.append(prompt)
        env = dict(os.environ)

    t0 = time.time()
    try:
        proc = subprocess.run(cmd, cwd=wd, env=env, capture_output=True, text=True, timeout=args.timeout)
        stdout, rc = proc.stdout, proc.returncode
        (wd / "stderr.txt").write_text(proc.stderr)
    except subprocess.TimeoutExpired as e:
        stdout, rc = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), "timeout"
    duration = time.time() - t0
    (wd / "stdout.txt").write_text(stdout)

    rec = {"system": args.system, "task_id": task["task_id"], "run": run_idx, "rc": rc,
           "duration_s": round(duration, 1), "model": args.model}
    answer = None
    if args.system in ("claude", "nodata"):
        try:
            # stream-json: one event per line, the full trace; the last "result" event has the totals.
            out = json.loads(next(l for l in reversed(stdout.splitlines()) if '"type":"result"' in l))
            rec.update(cost_usd=out.get("total_cost_usd"), num_turns=out.get("num_turns"),
                       models=list((out.get("modelUsage") or {}).keys()), is_error=out.get("is_error"))
            if args.system == "nodata":
                answer = parse_answer(out.get("result"))
        except (json.JSONDecodeError, StopIteration):
            rec["is_error"] = True
    else:
        usage = {}
        for line in stdout.splitlines():
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "turn.completed":
                for k, v in (ev.get("usage") or {}).items():
                    usage[k] = usage.get(k, 0) + v
        rec["usage"] = usage
    if answer is None and (wd / "answer.json").exists():
        answer = parse_answer((wd / "answer.json").read_text())
    if answer is None and (wd / "last_message.txt").exists():
        answer = parse_answer((wd / "last_message.txt").read_text())
    rec["hypothesis"] = (answer or {}).get("hypothesis")
    rec["workflow"] = (answer or {}).get("workflow")
    rec["workdir"] = str(wd)
    return rec


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--system", choices=["claude", "codex", "nodata"], required=True)
    p.add_argument("--subset", required=True)
    p.add_argument("--runs", type=int, default=1)
    p.add_argument("--work-root", type=Path, required=True)
    p.add_argument("--model")
    p.add_argument("--effort", help="claude only, e.g. medium (match SHELDON's config)")
    p.add_argument("--parallel", type=int, default=4)
    p.add_argument("--max-turns", type=int, default=60)
    p.add_argument("--timeout", type=int, default=1500)
    p.add_argument("--tag", default="", help="suffix for the results file, e.g. a model name")
    args = p.parse_args()

    out_path = PROJECT / "results" / f"{args.system}{args.tag}.jsonl"
    out_path.parent.mkdir(exist_ok=True)
    done = set()
    if out_path.exists():
        for line in out_path.read_text().splitlines():
            r = json.loads(line)
            if r.get("hypothesis"):
                done.add((r["task_id"], r["run"]))
    tasks = [json.loads(l) for l in open(args.subset)]
    jobs = [(t, k) for t in tasks for k in range(args.runs) if (t["task_id"], k) not in done]
    print(f"{len(jobs)} runs to do ({len(done)} already done)", flush=True)

    with ThreadPoolExecutor(args.parallel) as ex:
        for rec in ex.map(lambda j: run_one(args, *j), jobs):
            with open(out_path, "a") as f:
                f.write(json.dumps(rec) + "\n")
            print(f"{rec['task_id']} run{rec['run']}: rc={rec['rc']} {rec['duration_s']}s "
                  f"cost={rec.get('cost_usd')} answered={bool(rec['hypothesis'])}", flush=True)


if __name__ == "__main__":
    main()
