"""Answer-length control: rewrite each agent hypothesis as one short hypothesis, adding nothing.

Usage: python harness/condense.py <runs.jsonl> <out.jsonl> <work_root> [model] [v3]
v3: the rewrite also sees the workflow and follows the answer-the-query-as-asked rules in PROMPT_V3.
The rewrite sees only the query and the agent's own answer, never the data or the gold.
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
runs_path, out_path, work_root = sys.argv[1], sys.argv[2], Path(sys.argv[3])
model = sys.argv[4] if len(sys.argv) > 4 else "claude-sonnet-5-5"
v3 = len(sys.argv) > 5 and sys.argv[5] == "v3"
tasks = {json.loads(l)["task_id"]: json.loads(l) for f in sorted((PROJECT / "subsets").glob("*.jsonl")) for l in open(f)}
work_root.mkdir(parents=True, exist_ok=True)

PROMPT = """Below is a research query and an analyst's answer. Rewrite the answer as ONE hypothesis of at most 40 words that answers the query: its context, its key variables, and the relationship between them. Keep only the analyst's main finding for this query. Do not add any information that is not in the answer. Reply with only the rewritten hypothesis.

Query: {query}

Answer: {hypothesis}"""

PROMPT_V3 = """Below is a research query and an analyst's answer, with the workflow behind it. Rewrite the answer as ONE hypothesis of at most 40 words that answers the query as asked.

- Context: name the population or data the query is about, in the query's own terms. Leave out analysis details such as scaling, binning, model type or sample size.
- Answer exactly what the query asks and nothing beside it: no contrasts with groups the query does not ask about, and no caveats or limitations.
- Where the query compares groups, periods or variables, give the measured value for each and say which is higher or lower, even when the difference is not significant.
- If the answer reports several findings, keep the one about the query's own variables.

Use only information in the answer and workflow. Reply with only the rewritten hypothesis.

Query: {query}

Answer: {hypothesis}

Workflow: {workflow}"""


def condense(rec):
    out = subprocess.run(["claude", "-p", (PROMPT_V3 if v3 else PROMPT).format(query=tasks[rec["task_id"]]["query"], hypothesis=rec["hypothesis"], workflow=rec.get("workflow", "")),
                          "--tools", "", "--model", model, "--output-format", "json", "--no-session-persistence",
                          "--safe-mode", "--settings", '{"outputStyle":"default"}'],
                         cwd=work_root, capture_output=True, text=True, timeout=300)
    return {**rec, "system": rec["system"] + ("-v3" if v3 else "-condensed"), "hypothesis": json.loads(out.stdout)["result"].strip(),
            "original_hypothesis": rec["hypothesis"]}


recs = [json.loads(l) for l in open(runs_path)]
with ThreadPoolExecutor(6) as ex, open(out_path, "w") as f:
    for r in ex.map(condense, recs):
        f.write(json.dumps(r) + "\n")
print(f"wrote {len(recs)} to {out_path}")
