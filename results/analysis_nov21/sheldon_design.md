# How SHELDON works, and where to change it

Paths are relative to `sheldon/` (upstream commit 7fbf027) unless they start with `results/`; line numbers are for the working tree, which includes our edits. Run counts come from the ten staged pilot traces in `cs224v_traces_2026-11-02.zip`. Session-mode traces no longer exist, so session statements come from the code.

## 1. What SHELDON is

SHELDON is a loop that keeps two lists at once. One is a list of hypotheses (claims about the answer). The other is a list of observations (checkable facts found by running something). The paper's claim is that searching observations explicitly helps; removing that space costs most in the README ablation (`README.md:100-108`).

Data structures, all in `sheldon/methods/sheldon/state.py`:

- **Hypothesis** (`state.py:43`): id, statement, rationale, region, status (`pending`, `tested` or `shelved`, `state.py:16`), a parent id (a refinement is a new sibling), the scores it measured, and `artifact`, a file path.
- **Observation** (`state.py:71`): content, region, sources (ids of tool retrievals such as `r3.json`), and `verdicts`, a map from hypothesis id to `{relation, why}`, where relation is `supports`, `refutes` or `neutral`. These are the support/refute links. `State.counts` (`state.py:323`) tallies them per hypothesis.
- **Region** (`state.py:33`): a named bucket under an `axis`. There is one map for hypotheses (kinds of answer) and one for observations (kinds of evidence, meaning where and how to look). Each map is capped at `max_regions` (10); when full, a separate call folds regions together (`loop.py:77-80`, `stages.py:115-145`).
- **Ranking** (`state.py:260`): best score, then supports minus refutes. With no score (DiscoveryBench), it rests on the model's own verdict counts.

The state is plain Python rendered into prompt text (`render_*`, `state.py:391` on).

## 2. One round

The driver is `Sheldon.run` (`loop.py:109-179`). Before round 1 it makes a **plan** call (splits the task into situation, deliverable, requirements; `stages.py:46`) and, in our prior arms, a **prior** call (`stages.py:65`). It then runs up to `max_rounds` rounds and always ends with **finalize**, whatever the budget (`stages.py:366`, `required=True`).

```mermaid
flowchart TD
  P[plan, prior] --> E
  subgraph Round
    E[explore: tools, proposes hypotheses and regions] --> S{pending > select_k?}
    S -- yes --> SEL[select]
    S -- no --> CA
    SEL --> CA[candidate analysis: one sub-agent loop per hypothesis, concurrent, tools]
    CA --> CMP[comparative analysis: tools, cross-hypothesis observations]
    CMP --> X[exploit: keep, repair, refine or shelve each]
  end
  X -->|next round, budget left| E
  X -->|budget or cap hit| F[finalize: one answer]
```

| Stage | Input | Output (apply function) | Tools | LLM calls, staged, our config |
|---|---|---|---|---|
| explore (`stages.py:148`) | task, region maps, hypotheses, observations, last round's evidence, revivable shelved items | new regions, `n` hypotheses, revive list (`apply_explore`) | yes, up to 20 shell calls | round 1: mean 9 (6-13); round 2: mean 6 |
| select (`stages.py:205-237`) | pending candidates, kept ones | at most `select_k`=5; others shelved | yes, up to 2 | 0 in practice: skipped in round 1 and when pending <= 5 |
| candidate analysis (`candidate_analysis.py:234`) | one hypothesis | observations with verdicts, optional revised claim, notes, file path | yes, up to 12 | about 4-7 per hypothesis, 3 in parallel; round 1 total mean 19.5 |
| comparative analysis (`stages.py:263`) | all tested hypotheses, observations | cross-hypothesis observations | yes, up to 10 | mean 5 |
| exploit (`stages.py:302-345`) | tested hypotheses with their supporting/refuting observations | one op per hypothesis; unlisted ones are kept | yes, up to 4 | mean 3 |
| finalize | section 3 | `{answer, file_path}` | up to 20, usually 0 | 1 (+1 condense) |

A "call" in `max_calls` means one model request (`Usage(calls=1)`, `core/llm.py:222,449`), so every tool turn costs one.

**Candidate analysis** is where hypotheses are tested. With a score function it iterates up to `candidate_analysis_max_evals`; without one (DiscoveryBench) it stops when the agent sets `done` or files nothing new (`candidate_analysis.py:344-346`), so it is normally one iteration.

**Staged vs session** (`session.py`): staged makes every stage a fresh call over freshly rendered state. Session mode makes explore, select, comparative analysis and exploit turns of one conversation per round (`session.py:158-195`). Later turns get only what changed since the model last saw it (`Session.delta`, `session.py:70-85`), and the model sees its own earlier tool output from that round. Candidate analysis stays outside the conversation, and a new round starts a new one (`session.py:13-14,188`). Stages and ceilings are the same, so call counts should be similar; the saving is tokens (inference, not measured).

### Walk-through: nls_ses-3-0 (staged, 43 requests, stop `budget:max_calls=40`)

Plan: 1 call. Round 1: 30 calls. Explore (9 calls) ran `ls data`, `ls $SHELDON_RETRIEVALS`, two Python attempts that failed on the working directory, then a logistic regression with an SES x gender interaction (LRT p=0.75). It proposed h1 (uniform effect), h2 (stronger for females), h3 (one gender only) and six regions. Candidate analysis ran three loops at once (5, 4 and 4 calls), one iteration each, each writing a script to `/tmp` and filing three observations (o1-o9). h1 was revised into h4 (odds ratios 1.39/1.45 instead of 1.56/1.65). Comparative analysis (5 calls) re-ran a main-effects model and a bootstrap CI on the gender difference ([-0.194, 0.265]), filing o10-o12. Exploit (3 calls) kept h4 and shelved h2 and h3 (h1 was shelved behind h4, `candidate_analysis.py:125`).

Round 2. Explore (8 calls, 39 total) mostly re-read old retrieval JSON and reloaded the CSV, then proposed h5 (mediation by ability), h6 (race-stratified), h7 (threshold pattern). The three candidate loops all passed `budget.ok()` at 39 < 40, each made one call, and were cut off (`stopped_by: budget`, no observations). Comparative analysis and exploit made 0 calls, and exploit defaulted to "keep" (`stages.py:343`). h5-h7 ended `tested` with no evidence. Finalize was the 43rd request.

Across the ten pilot tasks: 41-43 requests each, 8 stopped on `max_calls`, 4 ended after one round, 6 reached round 2. Round 1 averages about 37 calls.

## 3. How the final answer is produced

`final_step` (`stages.py:351-367`) renders one prompt (`prompts/finalize.prompt`) containing the task, the plan's requirements, every hypothesis that is not still pending, best first (`s.ranked()`, so shelved and refuted ones are included), all observations, and up to 26,000 characters of raw retrievals (`render_retrievals`). One call returns the answer string; on DiscoveryBench there is no artifact or leader (`loop.py:40-68`), so the text goes through `parse_answer` (`discoverybench.py:156`) into `{hypothesis, workflow}`.

There is no merge step. "Merging" is whatever the model does with these instructions (upstream, `finalize.prompt:7-9`):

> Build the answer from the best-supported hypotheses and from what the observations ruled out.
> Cite the evidence the answer rests on where the format asks for it...
> Do not state as established what was only not refuted.

The only pull toward one claim is the answer spec (`discoverybench.py:70-74`): "exactly one JSON object ... hypothesis". In nls_ses-3-0 the final text is h4 plus the quartile gaps from h2's observations, the bootstrap CI, and mediation models. `results/NOTES-2026-11-16.md:113-119` records the same elsewhere (archaeology merged h1, h4 and h3; psychology split into three sub-hypotheses). No code decides which hypotheses to combine.

Upstream: `finalize.prompt:7-9,16-26`. Ours: the prior (`stages.py:65-77`, `prior.prompt`, `explore.prompt:25-27,42-47`, `finalize.prompt:10-12,35-40`: "keep its claim unless the observations go against it"); `concise_final` (`loop.py:65-67`, `stages.py:80-92`, `condense.prompt`: one extra call rewriting the result as one claim of at most 40 words, original kept as `full_hypothesis`); `method_axis` (`explore.prompt:21-24`); and `benchmarks/discoverybench.py` with the `cs224v_*.yaml` configs (untracked in `git status`, also in `patches/sheldon-discoverybench.patch`).

## 4. State: upstream design or our adapter?

**Upstream design.** Our `git status` shows `probes.py`, `runner.py`, `base.py`, `candidate_analysis.py`, `session.py`, `state.py` and `budget.py` unmodified.

- `ShellProbe.run` starts `bash -lc <command>` as a new subprocess every call (`core/probes.py:420,443`). `PythonProbe` runs each snippet in a new interpreter with only preloaded variables and a 10 s limit (`probes.py:251-297`, `core/sandbox.py:126-152`). No persistent interpreter exists in the `toolloop` engine or any benchmark. The `rlm` engine has a REPL only for one engine call; `codex` gives each call its own working directory (`engines/codex/engine.py:277`).
- What upstream does carry across calls and rounds: (a) the belief state, as text in prompts; (b) the per-task workspace directory that the shell opens in (`runner.py:302-317`), seeded by `Benchmark.workspace` (`benchmarks/base.py:158`); (c) `r<N>.json` files for every tool call, which the shell tool's description points to (`probes.py:356-362`, `_write` at `probes.py:802`); (d) on executable or scored benchmarks, artifact files.
- **Where upstream gives real files.** `skydiscover` seeds a read-only starting program into the workspace (`benchmarks/skydiscover.py:1045`), has an `evaluate_program` probe (`:571`), writes each iteration to `hd_<id>_<i>.py` (`candidate_analysis.py:49-57`), starts later iterations from the previous or ancestor file (`:253-264`) and has finalize run the best file (`loop.py:46-50`). `arc_agi` has candidate programs (`transform(grid)`) executed by `realize` (`arc_agi.py:176,269`). `orca_bench` gives a shell in a source checkout; `med_dx` gives query probes only.
- **`executable` and `scored`** (`run.py:74-94`): `executable` is true when the benchmark sets `executable_candidates` (`base.py:46`; default False) and a `run_python`/`run_shell`/objective probe exists. `scored` is true when the benchmark names an `objective_probe` and `objective_key` (`base.py:58,62`; default empty) and the probe is offered. They switch on artifact paths, base-artifact hints, `repair`, the leader and score-driven stopping. DiscoveryBench sets neither, so all are off (`candidate_analysis.py:252`; `repair` becomes `keep`, `stages.py:323`).

**Ours.** `discoverybench.py` is not upstream; we wrote it. It gives a shell with our interpreter on PATH and a workspace holding only `data/` (`:171-186`), withholds `run_python` (no pandas or data), and `probes: []` in the config drops the generic `web_search`/`web_fetch`. So the statelessness is upstream's, but DiscoveryBench is a data-analysis task where re-loading and re-fitting each turn is wasteful. In the traces, agents wrote scripts to `/tmp`, round 2 explore re-read retrieval JSON by hand, and no prompt mentions saved files. A refinement's file path is also recorded on the parent, not the child (`candidate_analysis.py:308-309` runs before the revision at `:315-324`).

**Budget knobs** (code default / `configs/default.yaml`; our configs extend the yaml):

- `max_rounds` 4 (`budget.py:24`, `default.yaml:24`); `rounds` (6) is used only if `max_rounds` is null or 0 (`loop.py:126`).
- `max_calls` 40 (`budget.py:25`, `default.yaml:25`): model requests per task.
- `max_usd` 1.0 (ours 3.0), `max_seconds` (ours 1800), `round_reserve` 0.5 (`loop.py:145`).
- `explore_probe_calls` 8 in code (`stages.py:165`), 20 in yaml; `finalize_probe_calls` 6 and 20; `candidate_analysis_probe_calls` 12 (`candidate_analysis.py:272`); comparative analysis 10, exploit 4, select 2.
- `n_initial` 5 in code, 3 in yaml; `n_explore` 3; `select_k` 5; `candidate_analysis_max_evals` 3 (iterations, when unscored).

Nothing splits `max_calls` between stages: earlier stages spend what they want, and concurrent loops overshoot (41-43 total).

## 5. Where a stateful variant would hook in (estimated lines changed or added)

1. **Workspace manifest in prompts (about 25 lines).** Add a method beside `Run.workspace` (`run.py:99`) listing files outside `data/` with size and first line, or use the `changed` list each `ShellProbe` result already stores (`probes.py:~470`). Add it to `base_context` (`run.py:136`) and render it in `explore.prompt` (after `{{ seed }}`, line 38-41) and `candidate_analysis.prompt` (line 27-36). Session templates build their own context (`session.py:91-108`), so add it there too. Also tell the agent to write under the workspace, not `/tmp` (3 prompt lines), and set the artifact after the revision so a child keeps its file (3 lines).
2. **Persistent interpreter probe (about 100-130 lines).** A new `Probe` next to `PythonProbe` (`probes.py:251`) that holds a long-lived `python` process in the workspace, with timeout, restart and output cap; register it in `PROBE_FACTORIES` (`probes.py:917`) and return it from `DiscoveryBench.probes` (`discoverybench.py:180`). Candidate-analysis loops run concurrently and share probe objects through `ProbeSet.view` (`probes.py:740-763`), so give each loop its own interpreter, or variables collide. It saves tokens, not requests: each analysis step is still one model turn.
3. **Budget split (10-20 lines, or 0 for the config-only part).** Per-stage ceilings are config only. To reserve calls for comparative analysis, exploit and finalize, cap steps in `candidate_analysis.one` (`:272`) using `budget.calls_left()` (`budget.py:74`) and refuse to open a round whose calls are not available, mirroring the `round_reserve` check (`loop.py:139-148`).
4. **Single-hypothesis finalize (5-20 lines).** In `final_step` (`stages.py:359-365`) pass only `ranked[:1]` plus `render_evidence([id])` instead of every hypothesis, and change `finalize.prompt:7` from "best-supported hypotheses" to "the single best-supported hypothesis, stated as one claim". Without scores `ranked()` uses supports minus refutes, so add a choice step (about 15 lines, one extra call) rather than trust it. Our `condense` call (`loop.py:65`) already rewrites to one claim after the fact.
