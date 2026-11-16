"""Build InsightBench task files: the full benchmark plus fixed pilot and smoke subsets.

Usage: python harness/make_subset_insightbench.py <insight_bench_repo> <out_dir>
Writes ib_full100.jsonl (all 100 flags), ib_pilot10.jsonl and ib_smoke1.jsonl.

Every flag is kept; nothing is filtered. Each task carries labels so results can be
reported overall (comparable to the paper) and per slice:

- task_class: "planted" or "null_control". Null controls test false positives (per the
  maintainers, ServiceNow/insight-bench#19; the paper does not describe them): flags
  whose CSV is shared across categories (47-62, 80-94; one generic incidents table, gold
  is a negated trend or "There was no column X to conduct any analysis"), and flags
  95-100, variants of flag 1 (same goal and header) whose gold negates flag 1's.
- duplicate_of: lowest-numbered flag with the same primary CSV, if any (e.g. 63-79 are
  re-annotations of 16-31), so analyses can restrict to independent datasets.
- gold_insights: the official gold, verbatim from flag-N.json (what the paper's scorer reads).
- gold_insights_notebook: the official gold with its empty entries filled from
  flag-N.ipynb; every non-empty entry stays verbatim. Upstream extraction
  (benchmarks.extract_notebook_info) reads insight cells with json.loads and falls back to
  a double-quote-only regex, so cells written as single-quoted Python dicts come out as
  "" (flags 34, 36, 41, 51), and insights written as f-strings are lost (flags 97-100).
  Here cells are read with ast.literal_eval, falling back to the cell's stored output.
  With this, every flag has non-empty gold.
- gold_issues: known problems, e.g. empty official gold or flag-45's description naming
  columns its CSV lacks (ServiceNow/insight-bench#22).
- paper_difficulty: 1-4 from the paper's Table 2 (flags 1-30 only; the repo has none).

The pilot is 8 planted, non-duplicate flags (one per category, the rest by category
size) and 2 null controls (one with trend-style gold, one with no-analysis gold).
"""
import ast
import hashlib
import json
import random
import re
import sys
import warnings
from collections import defaultdict
from pathlib import Path

SEED = 224
N_PLANTED, N_NULL = 8, 2

CATEGORY = {
    "Incident Management": "incident",
    "Incidents Management": "incident",
    "Incidents Management.": "incident",
    "Finance Management": "finance",
    "Financial Management": "finance",
    "Goal Management": "goal",
    "Strategic Goal Management": "goal",
    "User Management": "user",
    "Asset Management": "asset",
    "Asset Management & User Management": "asset+user",
    "Finance Management and User Management": "finance+user",
}
FLAG1_NULL_VARIANTS = {95, 96, 97, 98, 99, 100}
PAPER_DIFFICULTY = {1: 4, 2: 3, 3: 2, 4: 4, 5: 2, 6: 4, 7: 3, 8: 2, 9: 4, 10: 3, 11: 4, 12: 1, 13: 2, 14: 4, 15: 4,
                    16: 2, 17: 3, 18: 3, 19: 3, 20: 2, 21: 2, 22: 3, 23: 3, 24: 3, 25: 2, 26: 2, 27: 3, 28: 2,
                    29: 2, 30: 3}
DESCRIPTION_MISMATCH = {45}
NO_ANALYSIS_GOLD = re.compile(r"could not|not (present|found) in|no column|unable to|cannot be", re.I)


def notebook_insights(path, official):
    """Official insights with empty entries filled from the notebook's dict cells.

    Upstream emits one insight per code cell starting with "{", in notebook order, so the
    i-th such cell is the source of official[i].
    """
    cells = [c for c in json.loads(path.read_text())["cells"]
             if c["cell_type"] == "code" and "".join(c["source"]).strip().startswith("{")]
    out = list(official)
    for i, c in enumerate(cells[:len(out)]):
        if out[i].strip():
            continue
        # The cell source first; then its stored output, which holds the rendered dict when
        # the insight is an f-string computed at run time (flags 97-100).
        sources = ["".join(c["source"]).strip()] + [
            "".join(o.get("data", {}).get("text/plain", "")) for o in c.get("outputs", [])]
        for src in sources:
            text = _literal(src).get("insight")
            if isinstance(text, str) and text.strip():
                out[i] = text.strip()
                break
    return out


def _literal(src):
    try:
        d = json.loads(src)
    except ValueError:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", SyntaxWarning)
                d = ast.literal_eval(src)
        except (ValueError, SyntaxError):
            return {}
    return d if isinstance(d, dict) else {}


repo, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
project = Path(__file__).resolve().parent.parent
out_dir.mkdir(parents=True, exist_ok=True)

tasks, md5 = [], {}
for n in range(1, 101):
    path = repo / "data" / "notebooks" / f"flag-{n}.json"
    d = json.loads(path.read_text())
    m = d["metadata"]
    csvs = [p for p in (d["dataset_csv_path"], d.get("user_dataset_csv_path")) if p]
    md5[n] = hashlib.md5((repo / csvs[0]).read_bytes()).hexdigest()
    nb_gold = notebook_insights(path.with_suffix(".ipynb"), d["insights"])
    issues = []
    if n_empty := sum(not i.strip() for i in d["insights"]):
        issues.append(f"{n_empty} empty official gold insight(s)")
    if n_filled := sum(1 for a, b in zip(d["insights"], nb_gold) if a != b):
        issues.append(f"{n_filled} filled from notebook")
    if n in DESCRIPTION_MISMATCH:
        issues.append("description names columns the CSV lacks (upstream #22)")
    tasks.append({
        "task_id": f"flag-{n}",
        "category": CATEGORY[m["category"]],
        "task_class": None,
        "duplicate_of": None,
        "paper_difficulty": PAPER_DIFFICULTY.get(n),
        "json_path": str(path.resolve().relative_to(project)),
        "notebook_path": str(path.with_suffix(".ipynb").resolve().relative_to(project)),
        "csv_paths": [str((repo / p).resolve().relative_to(project)) for p in csvs],
        "goal": m["goal"],
        "role": m["role"],
        "dataset_description": m["dataset_description"],
        "gold_insights": d["insights"],
        "gold_insights_notebook": nb_gold,
        "gold_summary": d["summary"].strip(),
        "gold_issues": issues,
    })

cats_by_csv, first_by_csv = defaultdict(set), {}
for n, t in enumerate(tasks, 1):
    cats_by_csv[md5[n]].add(t["category"])
    first_by_csv.setdefault(md5[n], n)
for n, t in enumerate(tasks, 1):
    null = len(cats_by_csv[md5[n]]) > 1 or n in FLAG1_NULL_VARIANTS
    t["task_class"] = "null_control" if null else "planted"
    if first_by_csv[md5[n]] != n and len(cats_by_csv[md5[n]]) == 1:
        t["duplicate_of"] = f"flag-{first_by_csv[md5[n]]}"

rng = random.Random(SEED)
planted = defaultdict(list)
for t in tasks:
    if t["task_class"] == "planted" and not t["duplicate_of"]:
        planted[t["category"]].append(t)
for c in sorted(planted):
    rng.shuffle(planted[c])
sizes = {c: len(v) for c, v in planted.items()}
alloc = {c: 1 for c in sizes}
rest, total = N_PLANTED - len(sizes), sum(sizes.values())
quotas = {c: rest * sizes[c] / total for c in sizes}
for c in sizes:
    alloc[c] += int(quotas[c])
for c in sorted(sizes, key=lambda c: quotas[c] - int(quotas[c]), reverse=True)[:N_PLANTED - sum(alloc.values())]:
    alloc[c] += 1
nulls = [t for t in tasks if t["task_class"] == "null_control" and not t["duplicate_of"]]
no_analysis = [t for t in nulls if any(NO_ANALYSIS_GOLD.search(i) for i in t["gold_insights"])]
trend_style = [t for t in nulls if t not in no_analysis]
null_pick = [rng.choice(trend_style), rng.choice(no_analysis)][:N_NULL]

flag_no = lambda t: int(t["task_id"].split("-")[1])
pilot = sorted([t for c in sorted(planted) for t in planted[c][:alloc[c]]] + null_pick, key=flag_no)
smoke = [next(t for t in pilot if t["task_class"] == "planted" and len(t["csv_paths"]) == 1)]

for name, subset in [("ib_full100", tasks), ("ib_pilot10", pilot), ("ib_smoke1", smoke)]:
    with open(out_dir / f"{name}.jsonl", "w") as f:
        for t in subset:
            f.write(json.dumps(t) + "\n")

count = lambda pred: sum(1 for t in tasks if pred(t))
print(f"full: {len(tasks)} flags | planted {count(lambda t: t['task_class'] == 'planted')}, "
      f"null_control {count(lambda t: t['task_class'] == 'null_control')} | "
      f"duplicates {count(lambda t: t['duplicate_of'])} | with gold issues {count(lambda t: t['gold_issues'])}")
for t in tasks:
    if t["gold_issues"]:
        print(f"  {t['task_id']:9s} {'; '.join(t['gold_issues'])}")
print(f"pilot planted allocation {dict(sorted(alloc.items()))}")
for t in pilot:
    print(f"  {t['task_id']:9s} {t['task_class']:12s} {t['category']:13s} csvs={len(t['csv_paths'])} "
          f"gold={len(t['gold_insights'])}  {t['gold_insights'][0][:60]}")
print(f"smoke: {smoke[0]['task_id']}")
