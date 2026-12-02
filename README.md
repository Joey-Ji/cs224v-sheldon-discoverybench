# CS 224V: Stateful SHELDON on DiscoveryBench

Joey Ji and Patrick Zakrzewski, CS 224V (Fall 2026).

We evaluate SHELDON, Stanford OVAL's hypothesis-driven reasoning agent, on DiscoveryBench (real data-analysis tasks from published studies, scored with the HMS hypothesis-matching judge), and adapt it for multi-step data analysis. The adapted version is **Stateful SHELDON**.

## Results (final, test split)

24 test tasks × 3 runs, every agent on Claude Sonnet 5.5, every answer shortened to one claim by the same rewrite (`v3`) before grading, 3 judge passes. Source: `results/analysis_nov21/test55_fair_report.json`.

| Agent | Mean HMS (0–1) | Mean per-task SD across runs | Tasks where all runs agree on zero vs nonzero |
|---|---|---|---|
| **Stateful SHELDON** | **0.397** | 0.098 | 18/24 |
| Claude Code | 0.361 | 0.084 | 21/24 |
| Original SHELDON | 0.351 | 0.106 | 20/24 |
| No data access (control) | 0.191 | 0.069 | 20/24 |

How to read this (likely Q&A):

- **+13% over the original SHELDON** is 0.397 / 0.351. The paired task-level difference is +0.046 with a bootstrap 95% CI of [−0.013, +0.11] (10 tasks better, 7 worse). Stateful SHELDON is ahead of Claude Code by +0.036, CI [−0.045, +0.124]. Neither gap is statistically significant with 24 tasks.
- **The answer rewrite matters.** Graded on the agents' own unshortened answers, the order changes: original SHELDON 0.370, stateful 0.349, Claude Code 0.302, no data 0.177 (same report file, keys without `.v3`). The poster uses the v3 numbers because every agent gets the same rewrite.
- **Consistency:** stateful runs vary slightly less than the original SHELDON's (SD 0.098 vs 0.106), but Claude Code varies least (0.084).
- **Failures come from answer selection.** In 17 low-scoring dev tasks, the evidence table already held the gold finding in all 17 (12 fully, 5 partly); the final answer reported the wrong part. See `results/analysis_nov30/dev2_failure_classes.md`.
- **The no-data control scores 0.19,** so some DiscoveryBench golds can be guessed without the data. `harness/audit.py` checks whether each gold can be reproduced from the task's own data.
- **Codex:** there is no Codex baseline. The only Codex run is a one-task smoke test of SHELDON on the Codex engine (`results/sheldon_runs/discoverybench__sheldon__pilot10__cs224v-session-codex-caengine__*`).

## What Stateful SHELDON changes

Both SHELDON versions run in session mode with two extra steps: a no-data prior hypothesis (`prior`) and a one-claim final answer (`concise_final`). Stateful SHELDON adds two config flags (`sheldon_stateful/configs/experiments/cs224v_db_session_claudecode_stateful.yaml`):

1. **Shared workspace (`stateful_workspace`).** Tables and scripts that any stage writes are saved under the task's `derived/` folder with a `MANIFEST.md`, and the list is put into every later tool-using prompt (`prompts/workspace.prompt`). Later rounds reuse earlier results instead of recomputing them.
2. **Pick step (`finalize_pick`).** Before the final answer, one call chooses the single tested hypothesis that best answers the question (`prompts/pick.prompt`, `stages.py`), and the final answer states that finding and its direction (`prompts/finalize.prompt`).

The diff between the two versions touches `run.py`, `stages.py`, `candidate_analysis.py`, `loop.py`, `schemas.py`, `session.py` and the prompts. Both are shipped as patches against upstream SHELDON `7fbf027`:

- `patches/sheldon-discoverybench.patch`: the original SHELDON with our DiscoveryBench adapter, Claude Code engine, configs and the `prior` / `concise_final` options.
- `patches/sheldon-stateful.patch`: everything above plus the stateful changes.

## Demo example (the video)

Task `archaeology-28-0`: "In which century did the Monuments Count, Copper & Gold and summed social capital see significant simultaneous decline?" Gold: around 1000 BCE.

Stateful SHELDON, run 0 (`results/sheldon_runs/test55/discoverybench__sheldon__main60__cs224v-stateful-v2-test55-s0__08578136ec/`):

1. **Prior, before any data:** 15th century BCE.
2. **Round 1:** h1 (its prior) and h2 (2000–1700 BCE) are refuted; h3 (1300 BCE or later) is refined. A new hypothesis, h4 (1100–1000 BCE), is supported: in `capital.csv` all three series rise from 1500 to 1400 BCE and fall from 1100 to 1000 BCE. The first scripts crashed because the CSV uses comma decimals, and a later script fixed it with `decimal=','`.
3. **Round 2:** its evidence cites the round-1 files `h1_capital_sums.csv`, `h3_capital_sum.csv` and `h2_b.py`. h6 ("10th century instead?") is refuted; h7 (a drop larger than 1 SD in all three series at once) passes only for 1100–1000 BCE.
4. **Answer:** 11th century BCE. HMS 1.0 in all three judge passes.

The original SHELDON also solved this task (0.89, 1.0, 0.86), so the example shows how SHELDON works; the stateful gain is the aggregate result above. The trace is `traces/archaeology-28-0.jsonl` and the saved workspace is `workspace/archaeology-28-0/derived/`.

## Layout

- `discoverybench/`, `sheldon/`: upstream repos as submodules (`sheldon` at `7fbf027`).
- `patches/`: the two SHELDON patches above.
- `harness/`: subset builder, agent runner (Claude Code and no-data baselines), HMS judge, the v3 answer rewrite (`condense.py`), reports. `judge3.sh` runs three judge passes; `multipass_report.py` averages them and makes paired comparisons; `budget_guard.py` caps spend per run; `audit.py` is the gold-reproducibility audit.
- `subsets/`: `pilot10`, `main60`, `heldout10`, `smoke1`, and the final split `split_valid.json` / `valid_dev.jsonl` / `valid_test.jsonl` (24 test tasks).
- `results/`: answers (`<system>.<tag>.jsonl`) and judge scores (`*.scores.<judge>.jsonl`, passes 2–3 under `judgepasses/`), dated notes (`NOTES-*.md`, `PREREG.md`) and analyses (`analysis_*`).
- `results/sheldon_runs/`: run scripts (`run_test55.sh` produced the final table) and, for each test run, `config.json`, `predictions.jsonl`, `scores.jsonl` and `summary.json`. Full traces are kept only for the demo example; the rest (about 750 MB) stay local.
- `poster/`: poster PDF, PPTX and the scripts used to build it.

## Setup

```
git clone --recurse-submodules <this repo> && cd <repo>
python3.12 -m venv .venv && .venv/bin/pip install pandas numpy scipy statsmodels scikit-learn matplotlib openai pyreadstat
git -C sheldon apply ../patches/sheldon-discoverybench.patch                  # original SHELDON
git clone https://github.com/stanford-oval/sheldon sheldon_stateful && git -C sheldon_stateful checkout 7fbf027 \
  && git -C sheldon_stateful apply ../patches/sheldon-stateful.patch          # Stateful SHELDON
```

API keys go in `.env` / `sheldon/.env` (git-ignored). The SHELDON configs set `benchmark_opts.root` to an absolute path; change it to your checkout. The SHELDON runs use the Claude Code subscription engine, so run them with `OPENAI_API_KEY`, `OPENAI_BASE_URL` and `ANTHROPIC_API_KEY` unset.

## Run

```
.venv/bin/python harness/run_agent.py --system claude --subset subsets/pilot10.jsonl --runs 3 --work-root <dir outside repo>
.venv/bin/python harness/judge.py --results results/claude.jsonl --subset subsets/pilot10.jsonl --backend claude --model claude-sonnet-5-5 --work-root <dir>
.venv/bin/python harness/report.py results/claude.jsonl:results/claude.scores.claude-sonnet-5-5.jsonl
WORK_ROOT=<dir outside repo> bash results/sheldon_runs/run_test55.sh     # the final 24-task × 3-run comparison
```
