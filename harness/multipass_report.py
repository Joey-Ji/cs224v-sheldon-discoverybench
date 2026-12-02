"""Mean HMS over judge passes and runs, with a paired task-level comparison to a reference system.

Usage: python harness/multipass_report.py --subset subsets/pilot10.jsonl --ref nodata.sonnet46 nodata sheldon.sonnet46:0 ...
Each name is a results file stem; `:0` keeps run 0 only. Pass 1 is results/<name>.scores.<judge>.jsonl,
later passes are results/judgepasses/p*/<name>.scores.<judge>.jsonl.
"""
import argparse
import glob
import json
import random
import statistics as st
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
p = argparse.ArgumentParser()
p.add_argument("--subset", required=True)
p.add_argument("--judge", default="claude-sonnet-5-5")
p.add_argument("--ref")
p.add_argument("systems", nargs="+")
args = p.parse_args()
tasks = [json.loads(l)["task_id"] for l in open(PROJECT / args.subset)]


def per_task(spec):
    name, _, runs = spec.partition(":")
    keep = {int(r) for r in runs.split(",")} if runs else None
    files = [PROJECT / f"results/{name}.scores.{args.judge}.jsonl"]
    files += sorted(Path(f) for f in glob.glob(str(PROJECT / f"results/judgepasses/p*/{name}.scores.{args.judge}.jsonl")))
    by_task, by_pass = {t: [] for t in tasks}, []
    for f in files:
        rs = [json.loads(l) for l in open(f)]
        rs = [r for r in rs if r["task_id"] in by_task and (keep is None or r["run"] in keep)]
        if not rs:
            continue
        for r in rs:
            by_task[r["task_id"]].append(r["hms"])
        pt = {}
        for r in rs:
            pt.setdefault(r["task_id"], []).append(r["hms"])
        by_pass.append(st.mean(st.mean(v) for v in pt.values()))
    return {t: st.mean(v) for t, v in by_task.items() if v}, by_pass


def boot(diffs, n=10000):
    rng = random.Random(0)
    ms = sorted(st.mean(rng.choices(diffs, k=len(diffs))) for _ in range(n))
    return ms[int(0.025 * n)], ms[int(0.975 * n)]


ref = per_task(args.ref)[0] if args.ref else None
print(f"| System | Tasks | Judge passes | Mean HMS | Per-pass means | Paired diff vs {args.ref} [95% CI] | Tasks better / worse |")
print("|---|---|---|---|---|---|---|")
for spec in args.systems:
    pt, passes = per_task(spec)
    cmp = ""
    if ref is not None:
        common = [t for t in pt if t in ref]
        d = [pt[t] - ref[t] for t in common]
        lo, hi = boot(d)
        cmp = f"{st.mean(d):+.3f} [{lo:+.3f}, {hi:+.3f}] | {sum(x > 0.05 for x in d)} / {sum(x < -0.05 for x in d)}"
    print(f"| {spec} | {len(pt)} | {len(passes)} | {st.mean(pt.values()):.3f} | {' '.join(f'{x:.3f}' for x in passes)} | {cmp} |")
