"""Ledger-grounded final answer for SHELDON: rewrite each run's answer from the observations that run recorded.

Usage: python harness/ledger_final.py [--v2] <sheldon results.jsonl> <out.jsonl> <work_root> <run_idx>=<sheldon run dir> [...]
--v2: one-claim discipline (see PROMPT_V2); v1 added correct but unrequested claims, which HMS divides by.
Each results record (task_id, run) is matched to the run dir given for its run index; the step reads that run's
`sheldon.final` trace event (its tested hypotheses and observations) and writes one hypothesis from the query,
the run's final answer and its observations only (never the data or the gold). This is SHELDON's final step
applied to its saved state; Claude Code has no ledger, so it gets condense.py's PROMPT_V3 rewrite instead.
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
V2 = sys.argv[1] == "--v2"
argv = sys.argv[2:] if V2 else sys.argv[1:]
runs_path, out_path, work_root = argv[0], argv[1], Path(argv[2])
run_dirs = {int(k): Path(v) for k, v in (a.split("=", 1) for a in argv[3:])}
tasks = {json.loads(l)["task_id"]: json.loads(l) for f in sorted((PROJECT / "subsets").glob("*.jsonl")) for l in open(f)}
work_root.mkdir(parents=True, exist_ok=True)
MODEL = "claude-sonnet-5-5"

PROMPT = """Below is a research query, an analyst's final answer, and the observations the analyst recorded while analysing the data (each one a measured result). Write ONE hypothesis of at most 50 words that answers the query as asked.

- Lead with the direct answer to the query: the finding about the query's own variables, population and comparison. If an observation answers the query more directly than the final answer does, use the observation.
- Give the measured values: for each group, period or condition in the query's comparison that the observations measured (for example both groups being compared, or both original and replication studies), give its value and say which is higher or lower, even when the difference is not significant.
- Context: name the population or data in the query's own terms. Leave out analysis details such as scaling, binning, model type, sample size and p-values, unless the query asks about them.
- Nothing beside the answer: no caveats, limitations, robustness notes, or contrasts with groups the query does not ask about.

Use only information in the final answer and the observations. Reply with only the hypothesis.

Query: {query}

Final answer: {answer}

Observations:
{observations}"""


PROMPT_V2 = """Below is a research query, an analyst's final answer, and the observations the analyst recorded while analysing the data (each one a measured result). Use them to write ONE hypothesis, a single sentence of at most 40 words, that answers the query as asked.

- Choose the finding: the one measured result that answers the query most directly, about the query's own variables, population and comparison. If an observation answers the query more directly than the final answer does, use the observation.
- State it as exactly one claim: one relationship. Where the query compares groups, periods or conditions, give each side's measured value inside that same sentence and say which is higher or lower, even when the difference is not significant.
- Do not state the same fact twice (for example once per group when one sentence covers both), and add no second finding, mechanism, explanation, caveat, or group the query does not name.
- Context: name the population or data in the query's own terms. Leave out analysis details such as scaling, binning, model type, sample size and p-values, unless the query asks about them.

Use only information in the final answer and the observations. Reply with only the hypothesis.

Query: {query}

Final answer: {answer}

Observations:
{observations}"""


def observations(trace: Path, cap: int = 6000) -> str:
    final = None
    for line in open(trace, errors="replace"):
        if '"sheldon.final"' in line:
            final = json.loads(line)
    if not final:
        return "(none recorded)"
    return "\n".join(f"- {o.get('content', '')}" for o in final.get("observations", []))[:cap]


def rewrite(rec):
    trace = run_dirs[rec["run"]] / "traces" / f"{rec['task_id']}.jsonl"
    prompt = (PROMPT_V2 if V2 else PROMPT).format(query=tasks[rec["task_id"]]["query"], answer=rec["hypothesis"], observations=observations(trace))
    out = subprocess.run(["claude", "-p", "--tools", "", "--model", MODEL, "--output-format", "json", "--no-session-persistence",
                          "--safe-mode", "--settings", '{"outputStyle":"default"}'],
                         input=prompt, cwd=work_root, capture_output=True, text=True, timeout=600)
    d = json.loads(out.stdout)
    return {**rec, "system": rec["system"] + ("-ledger2" if V2 else "-ledger"), "hypothesis": d["result"].strip(),
            "original_hypothesis": rec["hypothesis"], "rewrite_cost_usd": d.get("total_cost_usd")}


recs = [json.loads(l) for l in open(runs_path)]
with ThreadPoolExecutor(6) as ex, open(out_path, "w") as f:
    for r in ex.map(rewrite, recs):
        f.write(json.dumps(r) + "\n")
print(f"wrote {len(recs)} to {out_path}")
