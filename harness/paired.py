"""Paired per-task comparison of two systems' HMS, overall and per dataset folder.

Usage: python harness/paired.py <subset.jsonl> <scoresA.jsonl> <scoresB.jsonl>
"""
import json
import random
import sys
from collections import defaultdict

subset, a_path, b_path = sys.argv[1:4]
ds = {t["task_id"]: t["dataset"] for t in map(json.loads, open(subset))}


def task_means(path):
    by = defaultdict(list)
    for s in map(json.loads, open(path)):
        by[s["task_id"]].append(s["hms"])
    return {t: sum(v) / len(v) for t, v in by.items()}


a, b = task_means(a_path), task_means(b_path)
tasks = sorted(set(a) & set(b))
diffs = [a[t] - b[t] for t in tasks]
rng = random.Random(0)
boots = sorted(sum(rng.choice(diffs) for _ in diffs) / len(diffs) for _ in range(5000))
print(f"paired mean diff (A-B) = {sum(diffs) / len(diffs):+.3f}  95% CI [{boots[125]:+.3f}, {boots[4875]:+.3f}]  "
      f"A>B on {sum(d > 0 for d in diffs)} tasks, A<B on {sum(d < 0 for d in diffs)}, tie {sum(d == 0 for d in diffs)}")
print("| Dataset | Tasks | A mean HMS | B mean HMS |\n|---|---|---|---|")
groups = defaultdict(list)
for t in tasks:
    groups[ds[t]].append(t)
for g, ts in sorted(groups.items()):
    print(f"| {g} | {len(ts)} | {sum(a[t] for t in ts) / len(ts):.2f} | {sum(b[t] for t in ts) / len(ts):.2f} |")
