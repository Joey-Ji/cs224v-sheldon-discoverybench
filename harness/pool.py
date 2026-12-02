"""Combine several runs of one system into one answer per task.

Usage:
  python harness/pool.py answers  <out.jsonl> <work_root> <results.jsonl> [runs, default all]
  python harness/pool.py evidence <out.jsonl> <work_root> <sheldon run dir> <sheldon run dir> ...

answers:  the combiner sees each run's final answer and workflow (works for any system).
evidence: the combiner also sees each SHELDON run's tested hypotheses and observations with their verdicts,
          read from the run's `sheldon.final` trace event.
Either way it writes one hypothesis per task under the same answer-as-asked rules as condense.py's PROMPT_V3,
seeing only the query, never the data or the gold.
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
mode, out_path, work_root, srcs = sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4:]
tasks = {json.loads(l)["task_id"]: json.loads(l) for f in sorted((PROJECT / "subsets").glob("*.jsonl")) for l in open(f)}
work_root.mkdir(parents=True, exist_ok=True)
MODEL = "claude-sonnet-5-5"

RULES = """Write ONE hypothesis of at most 40 words that answers the query as asked.

- Context: name the population or data the query is about, in the query's own terms. Leave out analysis details such as scaling, binning, model type or sample size.
- Answer exactly what the query asks and nothing beside it: no contrasts with groups the query does not ask about, and no caveats or limitations.
- Where the query compares groups, periods or variables, give the measured value for each and say which is higher or lower, even when the difference is not significant.

Use only information in the investigations below. Reply with only the hypothesis."""

HEAD = {
    "answers": "Below are {k} independent analyses of the same research query, each with its final answer and workflow. "
               "Where they disagree, keep the finding most of them support, with the values they report.",
    "evidence": "Below are {k} independent investigations of the same research query. Each lists the hypotheses it tested "
                "(with their final status), the observations it made on the data (with which hypotheses each supports or refutes), "
                "and its final answer. Pool the evidence: keep the finding about the query's own variables that the observations "
                "of the most investigations support directly, with the values they measured; prefer replicated measurements over a single run's.",
}


def ledger(trace: Path, cap: int = 7000) -> str:
    final = None
    for line in open(trace, errors="replace"):
        if '"sheldon.final"' in line:
            final = json.loads(line)
    if not final:
        return "(no record)"
    hs = [f"- [{h['id']}] ({h.get('status')}) {h.get('statement', '')}" for h in final.get("hypotheses", [])]
    os_ = []
    for o in final.get("observations", []):
        v = "; ".join(f"{rel.get('relation')} {hid}" for hid, rel in (o.get("verdicts") or {}).items())
        os_.append(f"- [{o['id']}] {o.get('content', '')}" + (f" ({v})" if v else ""))
    return ("Hypotheses tested:\n" + "\n".join(hs) + "\n\nObservations:\n" + "\n".join(os_))[:cap]


def gather():
    per = {}  # task -> list of blocks
    if mode == "answers":
        keep = set(map(int, srcs[1].split(","))) if len(srcs) > 1 else None
        for l in open(srcs[0]):
            r = json.loads(l)
            if keep is None or r["run"] in keep:
                per.setdefault(r["task_id"], []).append(f"Answer: {r['hypothesis']}\nWorkflow: {r.get('workflow', '')}")
        system = json.loads(open(srcs[0]).readline())["system"]
    else:
        for d in map(Path, srcs):
            ans = {json.loads(l)["task_id"]: json.loads(l)["answer"] for l in open(d / "predictions.jsonl")}
            for t, a in ans.items():
                a = a if isinstance(a, dict) else {"hypothesis": str(a)}
                per.setdefault(t, []).append(f"{ledger(d / 'traces' / f'{t}.jsonl')}\n\nFinal answer: {a.get('hypothesis', '')}")
        system = "sheldon"
    return per, system


def combine(item):
    t, blocks = item
    body = "\n\n".join(f"### Investigation {i + 1}\n{b}" for i, b in enumerate(blocks))
    prompt = f"{HEAD[mode].format(k=len(blocks))} {RULES}\n\nQuery: {tasks[t]['query']}\n\n{body}"
    out = subprocess.run(["claude", "-p", "--tools", "", "--model", MODEL, "--output-format", "json", "--no-session-persistence",
                          "--safe-mode", "--settings", '{"outputStyle":"default"}'],
                         input=prompt, cwd=work_root, capture_output=True, text=True, timeout=600)
    d = json.loads(out.stdout)
    return {"system": f"{system}-pool-{mode}", "task_id": t, "run": 0, "hypothesis": d["result"].strip(), "workflow": "",
            "n_pooled": len(blocks), "cost_usd": d.get("total_cost_usd")}


per, system = gather()
with ThreadPoolExecutor(6) as ex, open(out_path, "w") as f:
    for r in ex.map(combine, sorted(per.items())):
        f.write(json.dumps(r) + "\n")
print(f"wrote {len(per)} to {out_path}")
