# Pre-registration: valid-task evaluation (written 2026-11-21, before any run on these splits)

## Task set
- Source: the 60-task subset `subsets/main60.jsonl`, each task audited for whether a standalone script reproduces its gold hypothesis from the task's own data (`results/validity/`, verdicts in `batch{1,2,3}.jsonl`, scripts in `scripts/`).
- Valid = verdict `reproducible` (direction and any stated numbers within about 10%), excluding two tasks whose query states the gold's numbers. 32 tasks: `subsets/valid.jsonl`.
- Split (`results/validity/make_split.py`, seed 20261121): dev = 8 tasks (the 3 valid pilot/tuning tasks plus 5 drawn at random, at most 2 per dataset), test = the other 24. Files: `subsets/valid_dev.jsonl`, `subsets/valid_test.jsonl`, `subsets/split_valid.json`.
- Biology has only 2 valid tasks and both landed in dev, so the test set has no biology task.

## Rules
- All design and prompt iteration for new SHELDON variants happens on dev only. Test is run once per frozen system, 3 runs per task, and those are the reported numbers.
- Primary metric: HMS from `harness/judge.py` (judge Claude Sonnet 5.5), mean over tasks of the mean over runs. Report run-to-run consistency (mean per-task SD over runs; share of tasks whose 3 runs agree on zero vs non-zero) next to it.
- Confidence intervals: bootstrap resampling over datasets (cluster bootstrap), because tasks from the same dataset share answers.
- Secondary view only: drop tasks where the no-data baseline's first run scores ≥ 0.5, compare on runs 2–3.
- Report the full test set first; any other subset is labelled as secondary.

## Systems (all on Sonnet 4.6 via subscriptions, 3 runs per task, no cache)
- No-data control and Claude Code (with data).
- SHELDON current: session mode + prior answer + one-claim rewrite (`concise_final`), Claude Code backend (`configs/experiments/cs224v_db_session_claudecode.yaml`).
- Budget for every SHELDON system: `max_calls` 300, `max_seconds` 7200, `max_usd` none, `max_rounds` 4 (default). Per-stage limits stay at the config defaults. Runs should end because SHELDON finished its rounds, not because a cap was hit; calls per stage are logged.
- Stateful SHELDON v1 = SHELDON current + (a) derived files saved under the task workspace and listed in every stage's prompt, (b) a final step that picks the single best-supported hypothesis that answers the query and refines it only from that hypothesis's own observations. A persistent Python session is not part of v1.
