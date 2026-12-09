# Stateful SHELDON on DiscoveryBench

CS 224V (Fall 2026) final project by Joey Ji and Patrick Zakrzewski.

We evaluate SHELDON, Stanford OVAL's hypothesis-driven reasoning agent, on DiscoveryBench (data-analysis questions from published studies, graded with the HMS hypothesis-matching score). We also add two changes to it. The changed version is **Stateful SHELDON**.

## Results

These are the numbers in Table 1 of the paper. The test set is 24 tasks, run 3 times each, and every agent uses Claude Sonnet 5.5. Before grading, the same rewrite (`v3`) shortens every answer to a single claim. Each score is averaged over 3 judge passes.

| System | HMS (0–1) | Run-to-run SD |
|---|---|---|
| **Stateful SHELDON** | **0.397** | 0.098 |
| Claude Code | 0.361 | 0.084 |
| Original SHELDON | 0.351 | 0.106 |
| No data access (control) | 0.191 | 0.069 |
| Ablation: shared workspace only | 0.386 | 0.103 |
| Ablation: pick step only | 0.384 | 0.091 |

## 1. Reproduce the paper's numbers

This step makes no API calls, needs no setup beyond Python 3, and takes about a second:

```bash
git clone https://github.com/Joey-Ji/cs224v-sheldon-discoverybench && cd cs224v-sheldon-discoverybench
python3 harness/valid_report.py sheldon.current55.test.v3 sheldon.stateful55v2.test.v3 claudesonnet55.test.v3 \
  nodatasonnet55.test.v3 sheldon.ablws55.test.v3 sheldon.ablpick55.test.v3 --out /tmp/table1.json
```

Each printed line gives `mean_hms` and `mean_task_sd` for one system. To get the paper's appendix scores on the agents' original answers, drop `.v3` from the names.

## 2. Setup (only needed to rerun experiments)

You need git, Python 3.11 or newer, and the [Claude Code CLI](https://docs.claude.com/en/docs/claude-code) (`claude`), logged in. All the agents, the answer rewrite and the judge run through `claude -p`, so no API keys are needed.

```bash
git clone --recurse-submodules https://github.com/Joey-Ji/cs224v-sheldon-discoverybench && cd cs224v-sheldon-discoverybench
./setup.sh
```

`setup.sh` does the following:

- creates `.venv`, the pandas/statsmodels environment the agents' code runs in;
- applies our patch to original SHELDON in `sheldon/`;
- clones SHELDON again into `sheldon_stateful/` and applies the stateful patch;
- points both versions' configs at the local DiscoveryBench.

## 3. Rerun the experiments

The run scripts append to `results/<name>.jsonl`. Before rerunning, delete or move the committed results files for the systems you rerun. Unset `OPENAI_API_KEY`, `OPENAI_BASE_URL` and `ANTHROPIC_API_KEY` so that Claude Code uses your login.

```bash
export WORK_ROOT=/tmp/cs224v                           # scratch space outside the repo
bash results/sheldon_runs/run_test55.sh                # 4 systems x 24 test tasks x 3 runs, then judge pass 1
for s in nodatasonnet55.test claudesonnet55.test sheldon.current55.test sheldon.stateful55v2.test; do
  .venv/bin/python harness/condense.py results/$s.jsonl results/$s.v3.jsonl $WORK_ROOT/condense/$s claude-sonnet-5-5 v3   # v3 rewrite
  harness/judge3.sh $s.v3 subsets/valid_test.jsonl 3   # 3 judge passes
done
bash results/sheldon_runs/run_ablation.sh              # the two ablation arms (run, rewrite, judge)
```

Then run the command in step 1.

- **Cost:** each SHELDON system costs about $1.2 per task-run at list price, or about $90 for 72 task-runs. Claude Code and the no-data control cost much less.
- **Runtime:** with 4 tasks in parallel, one SHELDON run over the 24 tasks takes about 30 minutes, so a full system takes about 1.5 hours.

## What Stateful SHELDON changes

Both SHELDON versions run in session mode with a no-data prior hypothesis (`prior`) and a one-claim final answer (`concise_final`). Stateful SHELDON adds two config flags, set in `configs/experiments/cs224v_db_session_claudecode_stateful.yaml`:

1. **Shared workspace (`stateful_workspace`).** Tables and scripts written at any stage are saved to the task's `derived/` folder along with a `MANIFEST.md`. Every later tool-using prompt lists them, so later rounds reuse earlier results.
2. **Pick step (`finalize_pick`).** Before answering, one call chooses the tested hypothesis that best answers the question. The final answer then states that finding and its direction.

Both versions are stored as patches against upstream SHELDON commit `7fbf027`:

- `patches/sheldon-discoverybench.patch`: the DiscoveryBench adapter, the Claude Code engine, the configs and the `prior` / `concise_final` options.
- `patches/sheldon-stateful.patch`: everything in the first patch, plus the two changes above.

## Repository layout

| Path | Contents |
|---|---|
| `harness/` | Baseline runner (`run_agent.py`), HMS judge (`judge.py`, `judge3.sh`), v3 answer rewrite (`condense.py`), reports (`valid_report.py`, `multipass_report.py`), gold-reproducibility audit (`audit.py`), task sampler (`make_subset.py`), spending cap (`budget_guard.py`) |
| `subsets/` | Task lists. The final split is `split_valid.json`, with `valid_dev.jsonl` and `valid_test.jsonl` (24 test tasks). |
| `results/` | Agent answers (`<system>.<tag>.jsonl`), judge scores (`*.scores.claude-sonnet-5-5.jsonl`, with passes 2–3 under `judgepasses/`), dated notes and analyses (`analysis_*`) |
| `results/sheldon_runs/` | Run scripts, plus each test run's config, predictions and scores. The full trace and workspace are kept only for the demo task `archaeology-28-0`, in `test55/*stateful-v2-test55-s0*/`. |
| `discoverybench/`, `sheldon/` | Upstream repositories, as git submodules |
| `poster/` | Poster and the scripts that build it |
