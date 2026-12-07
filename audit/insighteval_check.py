"""Checks whether InsightEval's gold answers fit the tables it ships. No LLM.

Each check states, before it runs, what would make its claim false.

Usage:
  python audit/insighteval_check.py --repo <clone of zhenghaozhu23/InsightEval> \
      [--insightbench <clone of ServiceNow/insight-bench>]
"""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

import pandas as pd

RESULTS = []


def report(cid, claim, ok, evidence):
    RESULTS.append((cid, ok))
    print(f"\n[{cid}] {claim}\n    -> {'HOLDS' if ok else 'FAILS'}")
    for line in evidence:
        print("    " + line)


def task_no(path):
    return int(re.search(r"data_(\d+)", path.name).group(1))


def md5(path):
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def wrong_table(data):
    # 1. Rule fixed before counting: a task ships the wrong table if a column listed in the
    # task's own `table_schema` is absent from every CSV shipped for that task.
    # FALSE if the tasks this finds are not exactly 80-93.
    bad, ok_n = {}, 0
    for f in sorted(data.glob("jsons/data_*.json"), key=task_no):
        i = task_no(f)
        meta = json.load(open(f))["metadata"]
        want = re.findall(r"^Column: (.+?) \(", (meta.get("table_schema") or "") + "\n" +
                          (meta.get("user_table_schema") or ""), flags=re.M)
        have = set()
        for c in (data / f"csvs/data_{i}.csv", data / f"csvs/data_{i}_sysuser.csv"):
            if c.exists():
                have |= set(next(csv.reader(open(c, newline=""))))
        missing = [w for w in want if w not in have]
        if missing or not want:
            bad[i] = missing or ["(no schema listed)"]
        else:
            ok_n += 1
    report("1", "14 tasks (80-93) list schema columns that their shipped table lacks",
           sorted(bad) == list(range(80, 94)),
           [f"{ok_n} tasks: every schema column is in the shipped CSV", f"{len(bad)} tasks are not: {sorted(bad)}"] +
           [f"  task {i}: missing {m[:6]}{' ...' if len(m) > 6 else ''}" for i, m in sorted(bad.items())])


def false_gold(data):
    # 2. Tasks 7, 8, 9, 12: the gold says one named value has the most incidents.
    # FALSE for a task if that value has the strictly highest count in the shipped CSV.
    named = {7: ("assigned_to", "Beth Anglin"), 8: ("caller_id", "David Loo"),
             9: ("category", "Hardware"), 12: ("category", "Hardware")}
    ev, all_ok = [], True
    for i, (col, who) in named.items():
        gold = json.load(open(data / f"jsons/data_{i}.json"))["insights"]
        said = next(g for g in gold if who.split()[0] in g and "higher" in g)
        counts = pd.read_csv(data / f"csvs/data_{i}.csv")[col].value_counts()
        top_alone = counts.get(who, 0) == counts.max() and (counts == counts.max()).sum() == 1
        all_ok &= not top_alone
        ev += [f"task {i} gold: \"{said[:110]}\"", f"   shipped {col} counts: {counts.to_dict()}"]
    report("2", "In tasks 7, 8, 9 and 12 the value the gold calls highest is not highest in the shipped table",
           all_ok, ev)
    return set(named)


def shared_table(data, affected):
    # 3. FALSE if the tasks from checks 1 and 2 do not all ship the same byte-identical table.
    groups = {}
    for c in data.glob("csvs/data_*.csv"):
        if "_sysuser" not in c.name:
            groups.setdefault(md5(c), []).append(task_no(c))
    big = sorted(max(groups.values(), key=len))
    report("3", "Tasks 7, 8, 9, 12 and 80-93 all ship the same byte-identical table",
           affected | set(range(80, 94)) <= set(big), [f"largest identical group: {len(big)} tasks: {big}"])


def same_as_insightbench(data, ib):
    # 4. FALSE if the number of primary tables byte-identical to InsightBench's is not 96.
    same, diff = [], []
    for c in sorted(data.glob("csvs/data_*.csv"), key=task_no):
        if "_sysuser" in c.name:
            continue
        src = Path(ib) / f"data/notebooks/csvs/flag-{task_no(c)}.csv"
        (same if src.exists() and md5(c) == md5(src) else diff).append(task_no(c))
    report("4", "96 of 100 tables are byte-identical to InsightBench's table for the same task number",
           len(same) == 96, [f"identical: {len(same)}; different: {diff}"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--insightbench")
    args = ap.parse_args()
    data = Path(args.repo) / "data"
    wrong_table(data)
    affected = false_gold(data)
    shared_table(data, affected)
    if args.insightbench:
        same_as_insightbench(data, args.insightbench)
    else:
        print("\n[4] skipped: pass --insightbench to compare tables with InsightBench")
    print("\nSummary:", ", ".join(f"{c}={'holds' if ok else 'FAILS'}" for c, ok in RESULTS))
