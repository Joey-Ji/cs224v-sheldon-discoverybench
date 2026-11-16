# CS 224V: SHELDON on DiscoveryBench

Baselines (Claude Code, a no-data control, unmodified SHELDON) on the DiscoveryBench real test split, scored with a port of the official HMS judge.

## Layout

- `discoverybench/`, `sheldon/`, `insight-bench/`: upstream repos as submodules. InsightBench data issues and how the harness handles them are in [INSIGHTBENCH.md](INSIGHTBENCH.md).
- `patches/sheldon-discoverybench.patch`: our DiscoveryBench benchmark adapter, experiment configs and pricing entries for SHELDON. Apply with `git -C sheldon apply ../patches/sheldon-discoverybench.patch`.
- `harness/`: subset builder, agent runner, HMS judge, report and analysis scripts.
- `subsets/`: `pilot10.jsonl` (one task per dataset), `main60.jsonl` (stratified, seed 224) and `smoke1.jsonl` (one-task smoke test). InsightBench: `ib_full100.jsonl`, `ib_pilot10.jsonl`, `ib_smoke1.jsonl`.
- `results/`: agent answers (`<system>.<tag>.jsonl`), judge scores (`*.scores.<judge>.jsonl`), logs and failure analyses.

Full agent traces are kept outside the repo (shared separately).

## Setup

```
git clone --recurse-submodules <this repo>
python3.12 -m venv .venv && .venv/bin/pip install pandas numpy scipy statsmodels scikit-learn matplotlib openai pyreadstat
git -C sheldon apply ../patches/sheldon-discoverybench.patch
```

API keys go in `.env` / `sheldon/.env` (git-ignored). `sheldon/configs/experiments/cs224v_db_*.yaml` set `benchmark_opts.root` to an absolute path; change it to your checkout.

## Run

```
.venv/bin/python harness/run_agent.py --system claude --subset subsets/pilot10.jsonl --runs 3 --work-root <dir outside repo>
.venv/bin/python harness/judge.py --results results/claude.jsonl --subset subsets/pilot10.jsonl --backend claude --model claude-sonnet-5-5 --work-root <dir>
.venv/bin/python harness/report.py results/claude.jsonl:results/claude.scores.claude-sonnet-5-5.jsonl
```
