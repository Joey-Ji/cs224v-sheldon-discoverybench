"""Run a command and kill it once the list-price cost it adds passes a cap.

Usage: python harness/budget_guard.py --cap 20 --watch 'results/sheldon_runs/*tag*/traces/*.jsonl' [--watch ...] -- cmd args...

Cost is read from the files matching each --watch glob: `usage.cost_usd` on SHELDON trace `llm` events,
or a top-level `cost_usd` on result records (harness/run_agent.py). Only cost added after the guard starts
counts, so appending to an existing results file is fine. Checks every 30 s; on passing the cap it sends
SIGTERM to the command's whole process group and exits 3.
"""
import argparse
import glob
import json
import os
import signal
import subprocess
import sys
import time


def spent(patterns):
    total = 0.0
    for pat in patterns:
        for f in glob.glob(pat, recursive=True):
            try:
                for line in open(f, errors="replace"):
                    try:
                        r = json.loads(line)
                    except ValueError:
                        continue
                    if r.get("kind") == "llm":
                        total += (r.get("usage") or {}).get("cost_usd") or 0
                    elif isinstance(r.get("cost_usd"), (int, float)):
                        total += r["cost_usd"]
            except OSError:
                pass
    return total


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cap", type=float, required=True, help="list-price USD this command may add")
    p.add_argument("--watch", action="append", required=True)
    p.add_argument("cmd", nargs=argparse.REMAINDER)
    a = p.parse_args()
    cmd = a.cmd[1:] if a.cmd[:1] == ["--"] else a.cmd
    base = spent(a.watch)
    proc = subprocess.Popen(cmd, start_new_session=True)
    last = 0.0
    while proc.poll() is None:
        time.sleep(30)
        used = spent(a.watch) - base
        if used - last >= 1 or used > a.cap:
            print(f"[budget_guard] ${used:.2f} of ${a.cap:.2f}", flush=True)
            last = used
        if used > a.cap:
            os.killpg(proc.pid, signal.SIGTERM)
            proc.wait()
            print(f"[budget_guard] cap passed: stopped at ${used:.2f}", flush=True)
            sys.exit(3)
    print(f"[budget_guard] finished at ${spent(a.watch) - base:.2f} of ${a.cap:.2f}", flush=True)
    sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
