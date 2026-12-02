"""Accuracy and consistency on the valid-task splits, per PREREG.md.

Usage: python harness/valid_report.py <results stem> [<results stem> ...] [--out results/analysis_nov21/valid_report.json]
For each stem it reads every judge pass (results/<stem>.scores.<judge>.jsonl and results/judgepasses/p*/<stem>...),
averages HMS over passes per (task, run), then reports per split (all valid, dev, test):
mean HMS (task mean of run means), mean per-task SD over runs, share of tasks whose runs agree on zero vs non-zero,
and, against the first stem, the paired difference with a cluster bootstrap over datasets.
"""
import argparse
import collections
import glob
import json
import random
import statistics as st
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
JUDGE = "claude-sonnet-5-5"


def load(stem):
    files = [PROJECT / f"results/{stem}.scores.{JUDGE}.jsonl"] + sorted(map(Path, glob.glob(str(PROJECT / f"results/judgepasses/p*/{stem}.scores.{JUDGE}.jsonl"))))
    per = collections.defaultdict(list)  # (task, run) -> [hms per pass]
    passes = 0
    for f in files:
        if not f.exists():
            continue
        passes += 1
        for line in open(f):
            r = json.loads(line)
            per[(r["task_id"], r["run"])].append(r["hms"])
    runs = collections.defaultdict(dict)
    for (t, run), v in per.items():
        runs[t][run] = st.mean(v)
    return runs, passes


def summary(runs, ids):
    ids = [t for t in ids if t in runs]
    vals = {t: [runs[t][k] for k in sorted(runs[t])] for t in ids}
    out = {"tasks": len(ids), "runs_per_task": round(st.mean(len(v) for v in vals.values()), 2) if vals else 0}
    if not vals:
        return out
    out["mean_hms"] = round(st.mean(st.mean(v) for v in vals.values()), 3)
    multi = [v for v in vals.values() if len(v) > 1]
    if multi:
        out["mean_task_sd"] = round(st.mean(st.pstdev(v) for v in multi), 3)
        out["zero_nonzero_agree"] = f"{sum(all(x == 0 for x in v) or all(x > 0 for x in v) for v in multi)}/{len(multi)}"
    return out


def paired(a, b, ids, dataset_of, n=10000):
    ids = [t for t in ids if t in a and t in b]
    if not ids:
        return None
    d = {t: st.mean(a[t].values()) - st.mean(b[t].values()) for t in ids}
    clusters = collections.defaultdict(list)
    for t in ids:
        clusters[dataset_of[t]].append(d[t])
    keys = sorted(clusters)
    rnd = random.Random(0)
    bs = []
    for _ in range(n):
        pick = [x for k in rnd.choices(keys, k=len(keys)) for x in clusters[k]]
        bs.append(st.mean(pick))
    bs.sort()
    return {"diff": round(st.mean(d.values()), 3), "ci95": [round(bs[int(.025 * n)], 3), round(bs[int(.975 * n)], 3)],
            "wins": sum(x > 0 for x in d.values()), "losses": sum(x < 0 for x in d.values()), "tasks": len(ids)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("stems", nargs="+")
    p.add_argument("--out", default=str(PROJECT / "results/analysis_nov21/valid_report.json"))
    args = p.parse_args()
    split = json.load(open(PROJECT / "subsets/split_valid.json"))
    valid = [json.loads(l) for l in open(PROJECT / "subsets/valid.jsonl")]
    dataset_of = {r["task_id"]: r["dataset"] for r in valid}
    splits = {"valid": [r["task_id"] for r in valid], "dev": split["dev"], "test": split["test"]}
    data = {s: load(s) for s in args.stems}
    ref = args.stems[0]
    report = {}
    for s in args.stems:
        runs, passes = data[s]
        report[s] = {"judge_passes": passes}
        for name, ids in splits.items():
            report[s][name] = summary(runs, ids)
            if s != ref:
                report[s][name]["vs_" + ref] = paired(runs, data[ref][0], ids, dataset_of)
    json.dump(report, open(args.out, "w"), indent=1)
    for s, r in report.items():
        print(s, json.dumps(r))


if __name__ == "__main__":
    main()
