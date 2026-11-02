"""Aggregate run records and judge scores into accuracy + consistency tables.

Usage: python harness/report.py --threshold 0.5 results/claude.jsonl:results/claude.scores.haiku.jsonl ...
Each argument pairs a runs file with its scores file.
"""
import argparse
import json
import random
from collections import defaultdict
from math import comb


def load(path):
    return [json.loads(l) for l in open(path)]


def bootstrap_ci(task_means, n=2000, seed=0):
    rng = random.Random(seed)
    k = len(task_means)
    means = sorted(sum(rng.choice(task_means) for _ in range(k)) / k for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--threshold", type=float, default=0.5)
    p.add_argument("pairs", nargs="+")
    args = p.parse_args()

    print(f"| System | Tasks x runs | Mean HMS [95% CI] | Solve rate (HMS>={args.threshold}) | pass^k | "
          f"Solve-count histogram | Mean per-task HMS range | Answered | Median time (s) | Mean cost (USD) |")
    print("|" + "---|" * 10)
    per_task_rows = []
    for pair in args.pairs:
        runs_path, scores_path = pair.split(":")
        runs = {(r["task_id"], r["run"]): r for r in load(runs_path)}
        scores = load(scores_path)
        system = scores[0]["system"]
        by_task = defaultdict(list)
        for s in scores:
            by_task[s["task_id"]].append(s["hms"])
        k = min(len(v) for v in by_task.values())
        task_means = [sum(v) / len(v) for v in by_task.values()]
        lo, hi = bootstrap_ci(task_means)
        solves = {t: sum(h >= args.threshold - 1e-9 for h in v) for t, v in by_task.items()}
        n_runs = len(scores)
        solve_rate = sum(solves.values()) / n_runs
        # pass^k (tau-bench): chance that k sampled runs of a task all solve it.
        pass_k = sum(comb(c, k) / comb(len(by_task[t]), k) for t, c in solves.items()) / len(by_task)
        hist = defaultdict(int)
        for t, c in solves.items():
            hist[c] += 1
        hist_s = " ".join(f"{c}/{k}:{hist[c]}" for c in range(k, -1, -1))
        spread = sum(max(v) - min(v) for v in by_task.values()) / len(by_task)
        recs = [runs[(s["task_id"], s["run"])] for s in scores if (s["task_id"], s["run"]) in runs]
        answered = sum(bool(r.get("hypothesis")) for r in recs)
        times = sorted(r["duration_s"] for r in recs)
        costs = [r["cost_usd"] for r in recs if r.get("cost_usd") is not None]
        cost_s = f"{sum(costs) / len(costs):.3f}" if costs else "n/a"
        print(f"| {system} | {len(by_task)} x {k} | {sum(task_means) / len(task_means):.3f} [{lo:.2f}, {hi:.2f}] | "
              f"{solve_rate:.2f} | {pass_k:.2f} | {hist_s} | {spread:.2f} | {answered}/{len(recs)} | "
              f"{times[len(times) // 2]:.0f} | {cost_s} |")
        for t, v in sorted(by_task.items()):
            per_task_rows.append((t, system, " ".join(f"{h:.2f}" for h in v)))

    print("\n| Task | System | HMS per run |\n|---|---|---|")
    for row in sorted(per_task_rows):
        print("| " + " | ".join(row) + " |")


if __name__ == "__main__":
    main()
