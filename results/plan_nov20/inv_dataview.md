**Verdict: partly supported.** The mechanism the mentor describes is real: round 2 gets only text, no derived tables, and nobody tells it about files saved earlier. But in this run it is not what limits SHELDON. The 40-LLM-call cap uses up round 1, so round 2 barely runs at all. The claim that explore doesn't use tools is not supported.

## (a) Code: how state passes between rounds

- **No persistent Python state.** Every tool call is a fresh `bash -lc` subprocess (`sheldon/sheldon/core/probes.py:420,442-446`). DiscoveryBench offers only `run_shell`, with no `run_python` (`benchmarks/discoverybench.py:180-186`). So every analysis is a heredoc that reloads the CSV.
- **Every stage starts from a fresh prompt.** In staged mode this is `methods/sheldon/run.py:141-154` and `methods/stage.py:247-255`. Session mode shares one conversation per round across explore/select/comparative/exploit, but candidate analysis runs outside it, and "A new round opens a new conversation" (`methods/sheldon/session.py:14,172-173`).
- **Files survive but go unannounced.**
  - The workspace is one directory per task and stays on disk across rounds (`runner.py:302-304,315-317`).
  - The shell tool description points at `$SHELDON_RETRIEVALS`, which holds the round-1 tool outputs as JSON text (`probes.py:355-363`).
  - No prompt ever lists the workspace files.
  - The only file pointer is `h.artifact`, set to whatever path the candidate analysis reports (`candidate_analysis.py:308-309`, since DiscoveryBench is neither executable nor scored, `benchmarks/base.py:46,58`) and shown as "artifact: …" (`state.py:406-407`).
- **What the round-2 explore prompt contains** (`stages.py:148-163`, `prompts/explore.prompt:48-82`):
  - task situation
  - hypothesis and observation regions
  - hypotheses: statement, rationale, support/refute counts, artifact path, local notes up to 600 chars (`state.py:391-411`; notes cut at `candidate_analysis.py:325`)
  - evidence on last round's hypotheses
  - all observations as text with retrieval ids (`state.py:440-470`)

  The traced round-2 prompts had exactly these sections and ran 15.8k–42k chars. One file pointer did appear: "artifact: /tmp/analyze_psych.py" in meta_regression-0-2.
- **Round-1 files are often outside the workspace.** Candidate analyses wrote scripts to `/tmp`. In archaeology, h1 and h3 both reported `/tmp/pca_summary.py`; they ran concurrently, so one probably overwrote the other.

## (b) Traces (staged run, Oct 30, pilot10)

Script: `/private/tmp/claude-501/-Users-joey-VScode-StanfordCS-CS-224V-project/f13c3900-94d7-4178-9710-854de3877e9a/scratchpad/nov20/carryover/measure.py`. Output: `.../nov20/carryover/out.json`.

It matches each `tool_use` to its retrieval JSON (0 unmatched). The data-touch and modelling counts are regex heuristics. The column count looks for quoted or `.attr` names from the metadata, so it undercounts.

| task | rounds / stop | R1 explore shell calls (data / model) | cols seen R1 / total | R2 calls (raw reloads, retrieval-JSON reads) | R2 used R1 files | R2 obs |
|---|---|---|---|---|---|---|
| archaeology-17-0 | 1 / max_calls | 10 (9/6) | 27/64 | no R2 | – | – |
| plants-0-2 | 2 / nothing_to_test | 7 (5/3) | 4/60 | 7 explore (4, 1); explore cut by budget | 0 | 0 |
| meta_regression-0-2 | 2 / max_calls | 7 (7/4) | 6/60 | 9 explore + 13 CA (12, 4) | 0 | 0 |
| meta_regression_raw-10-0 | 2 / nothing_to_test | 6 (4/3) | 3/72 | 1 explore (1, 0) | 0 | 0 |
| nls_incarceration-12-0 | 2 / max_calls | 8 (6/3) | 5/6 | 8 + 6 CA (10, 4) | 0 (R1 saved .py + .png in workspace) | 0 |
| nls_raw-3-0 | 1 / max_calls | 13 (12/8) | 15/61 | no R2 | – | – |
| nls_ses-3-0 | 2 / max_calls | 9 (7/4) | 3/8 | 10 + 6 CA (4, 11) | 0 (R1 scripts in /tmp) | 0 |
| req_eng-7-0 | 1 / max_calls | 14 (12/0) | 2/202 | no R2 | – | – |
| worldbank-1-0 | 1 / max_calls | 10 (9/7) | 4/45 | no R2 | – | – |
| worldbank_indicators-3-0 | 2 / max_calls | 6 (5/3) | 2/258 | 6 explore (0, 5); cut by budget | 0 (R1 saved 2 CSVs in workspace) | 0 |

What the table shows:
- **Explore uses tools.** Round-1 explore made 6–14 shell calls, mostly on the data, and many fit models. But it looked narrowly: 2–6 columns on 7/10 tasks. The earlier analysis also found the hypotheses rarely varied in how the analysis was specified (`.../nov17/archive/cs224v_traces_2026-11-02/analysis/sheldon_trace_analysis.json`).
- **Round 2 never reuses round-1 files.** It reloads `./data/*.csv` or reads round-1 retrieval JSON as text.
- **"No observations in round 2" comes from the budget, not lost information.** Candidate analyses spent 39–41 of the 40 LLM calls in round 1 (7–28 per task), so 4/10 tasks never reached round 2. In the other 6, round-2 candidate analyses stopped `budget` after 2–5 turns (mostly `ls`/`head`), and comparative/exploit ran 0 iterations (`engine.done stopped_by=budget`).
- **The current best config probably has the same limit.** In `results/sheldon.sonnet46-session-prior.jsonl` every task used 37–44 calls in at most 2 rounds. I did not verify its stop reasons: that field is not stored there, and the session traces are lost.

## Cheap test (2 runs, ~$20 each, pilot10, current best session+prior+condense config)

Carry-over can only matter if round 2 actually runs, so both runs need a funded round 2.

- **Run 1 (round 2 funded, no carry-over):** `explore_probe_calls: 10`, `candidate_analysis_probe_calls: 6`, `max_calls` stays 40, so the cost is the same as before.
- **Run 2 = Run 1 + carry-over:**
  - Instruct explore and candidate analysis to save every derived table or filter to `./derived/<name>.csv`, plus one line each in `./derived/MANIFEST.md`.
  - Render the manifest into the explore, candidate-analysis and comparative prompts (about 10 lines in `stages.explore_step` / `candidate_analysis.one`, plus a template block).
  - Prompt-only fallback: "run `cat derived/MANIFEST.md` first". This needs no code, because the workspace persists.

Write both run folders into the project, not `/tmp`. Fix these measures before running:
1. **Did the change happen:** rounds completed, round-2 observations filed, and the share of round-2 shell calls that read `derived/` (Run 1 should be 0, Run 2 should be above 0).
2. **Primary:** judge every candidate (as in `results/candidates/`) and count tasks where a gold-matching candidate is first created in round 2, especially on the 5 never-proposed tasks. Fix the decision rule up front, e.g. carry-over helps only if Run 2 gains a gold-matching candidate on 2 or more of those 5 tasks than Run 1.
3. **Secondary:** final HMS over 3 judge passes, compared with the existing session-prior 0.200. Run 1 alone tells us whether funding round 2 helps; Run 2 minus Run 1 isolates carry-over.

With n=10, only a large effect will show.

## Not verified

- Session-mode traces are lost, so the per-call table covers staged mode only.
- The column and data-touch counts are heuristics.
- I did not check the round-1 workspace contents, because workspaces were not archived. Writes were detected from the `changed` lists and command regexes only.