# Plan: risk-minimal (assumes no new $50 and no new SHELDON branch)

## 1. Thesis

**"Does the data matter? Failure modes of a discovery agent and of DiscoveryBench."** Answers written without the data tie agents that analyse it. SHELDON's best config scores 0.194 on 20 tasks, the same as no-data Sonnet 4.6. On main60, Claude Code (Opus 5.5) with data scores 0.164 against 0.184 for no-data Opus (paired diff −0.020, bootstrap 95% CI −0.084 to +0.040, 1 judge pass). I recomputed this today from `results/{claude,nodata}.main60.scores.claude-sonnet-5-5.jsonl`. Contributions:
1. **Benchmark audit.** On 5–6 of 20 tasks the gold cannot be produced from the shipped files:
   - req_eng-7-0 gives 30/194;
   - the nls_incarceration-9-0 gold is the 1985 figure;
   - education spending vs GNI has r = −0.48.

   The judge gives 0.5 for vague agreement and 0 for precise contradiction. DSGym and DataSTORM App. D found the same problems independently.
2. **SHELDON failure taxonomy from traces:**
   - budget starvation: candidate analyses use 39–41 of the 40 calls, 4/10 tasks never reach round 2, and round 2 never reuses round-1 files;
   - the best candidate always comes from round 1;
   - merging leaves 4/5 finals below the best candidate;
   - a non-significant test overrides the observed direction (SES×sex);
   - in the education case, a mechanical share×GNI construct is used as evidence, and a lag search over ~15 tests yields p = .047.
3. **A checklist for agents and benchmarks**, each item tied to a measurement: shortcut filter, gold-reproducibility check, query-scoped single claim, and a funded round 2 with artifact carry-over (only if credit arrives).

## 2. Experiments

F = free (Claude Code subscription, local judge). P = SHELDON credit.

| id | what | tests | $ | h | owner | dep | changes story if |
|---|---|---|---|---|---|---|---|
| F1 | Shortcut filter on main60, rule written before scoring: drop a task if no-data run 0 HMS ≥ 0.5; compare Claude Code vs no-data on runs 1–2 | Data helps once shortcut tasks are removed (8/60 have a no-data mean ≥ 0.5) | 0 | 3 | Joey | – | CI above 0 → headline becomes "the benchmark hides the value of data" |
| F2 | Gold-reproducibility audit on ~20 more main60 tasks (Claude Code attempts each, a human checks) | Rate of unreproducible golds | 0 | 10 | Patrick | – | Under 10% → contribution 1 becomes case studies |
| F3 | Rescore 3 rewrites of each stored SHELDON answer (vague-agreeing / precise data-faithful / direction-first), 3 passes | Judge rewards wording over evidence | 0 | 5 | Joey | – | Scores barely move → drop the judge claim |
| F4 | Query-scoped rewrite (NOTES-2026-11-16 §5) of `results/sheldon.sonnet46-session-prior*.jsonl` | Held-out relation gap (0.41 vs 0.50) comes from wording | 0 | 3 | Joey | F3 | Gain ≥ 0.03 → report it, labelled as judge tuning |
| F5 | Claude Code, 2 rounds × 20 tasks; round 2 either gets the round-1 workspace plus `derived/MANIFEST.md` or starts clean | Derived artifacts help a data agent | 0 | 6 (unattended) | Joey | – | Clear gain → supports "add to any agent" at $0 |
| F6 | Freeze existing analyses as tables: `results/analysis_nov16/pertask.json`, oracle 0.129→0.147, `carryover/out.json`, edu recomputation | – | 0 | 4 | Patrick (edu), Joey (traces) | – | – |
| P1 | SHELDON pilot10, session+prior+condense, `explore_probe_calls: 10`, `candidate_analysis_probe_calls: 6`, plus carry-over; traces written into the project | Funded round 2 plus carry-over | ~20 | 4 | Joey | credit | A gold-matching candidate first appears in round 2 on ≥ 2 of the 5 never-proposed tasks |
| P2 | P1 without carry-over | Isolates carry-over | ~20 | 3 | Joey | P1, second $20 | P1 − P2 ≥ 2 tasks |
| X1 | QRData-Verified subset, no-data vs data (exact match) | Whether the problem is specific to DiscoveryBench | 0 | 6 | Patrick | F2 | No-data ≈ data → broader claim |

If only $20 arrives, run P1 alone against session-prior 0.200. It answers Harshit's question, and the share of round-2 shell calls that read `derived/` shows whether carry-over was used. The comparison is confounded, and the paper should say so. Extra-credit order: P1, then P2, then P1 on heldout10.

## 3. Timeline

In the 2026 calendar, 11/21 is a Saturday and 12/2 a Wednesday, but the context calls 11/21 Friday. Confirm the meeting day.

- **11/21:**
  - Mentor meeting.
  - Copy `scratchpad/nov20/{carryover,edu}` and the nov17 trace archive into the project, since /tmp was wiped before.
  - Commit the F1 rule to a file.
  - Patrick picks the F2 tasks.
- **11/22:** finish F1; launch F5, F3 and F4 unattended.
- **11/23–27 (Thanksgiving):** unattended jobs only, plus F2 at about 2 h/day. Run P1 only if credit lands by 11/25.
- **11/28:** freeze the poster results. Anything unfinished goes to future work.
- **11/29–30:** poster, demo video, README tested from a clean clone, talk rehearsal.
- **12/1:** print the poster.
- **12/2:** 60-second talk and poster session.
- **12/3 → finals deadline (date not in context):**
  - Write results from the frozen tables first, then the audit and related work, with the intro and abstract last.
  - P2 and X1 go in only if they finish by 12/5.

## 4. Poster, talk, demo

- **Talk (60 s):** "No-data guesses tie agents on DiscoveryBench. Half of SHELDON's losses have golds the data can't produce. The rest come from budget starvation and merged answers. Here is a checklist for both."
- **Panels:**
  1. Bar chart of SHELDON / no-data / Claude Code, on 20 tasks and on main60 before and after F1.
  2. Education case: gold vs our recomputation, and SHELDON's two errors.
  3. Trace timeline: calls per stage against the 40-call cap.
  4. Taxonomy counts.
  5. Checklist.
- **Demo (needs no credit):**
  - Replay the stored SES×sex trace: the odds ratios 1.56/1.65 equal exp(gold coefficients), yet the answer says "no significant difference".
  - Show it beside the no-data answer, with `harness/judge.py` re-run live on both.
  - Record it as a video. The README also runs `edu/analyze.py` on the shipped CSVs.

## 5. Paper outline → evidence

| Section | Filled by |
|---|---|
| Abstract/Intro | 0.194 vs 0.194; main60 −0.020; the 3 contributions |
| Related work | DiscoveryBench NoDataGuess, DSGym shortcut filter, DataSTORM App. D, QRData no-data result, BLADE, InsightEval (as a critique of InsightBench) |
| Core ideas | prior answer; one-claim rewrite (claims 2.9→1.7); F1 filter; reproducibility check |
| Experimental results | NOTES-2026-11-16 tables, F1, F3/F4, F5, P1/P2 if run |
| Analysis | taxonomy (notes §1–3), `carryover/out.json`, edu case, oracle 0.147 |
| Learned/future | carry-over design, BLADE-style scoring of valid alternative analyses |
| Appendix | prompts, HMS worked example (notes §4), per-task table |

## 6. Mentor asks (11/21)

1. Is the $50 coming by 11/25? If only $20 arrives, is P1 the run to make?
2. Will the new branch and `med50_codexround_schema_message.yaml` arrive by 11/24? If not, we freeze on 7fbf027 plus `patches/sheldon-discoverybench.patch`.
3. Is the benchmark-plus-failure-case framing acceptable, with the Sonnet 5.5 judge and filters pre-registered as of 11/21?
4. Which "DataSTORM/George" paper did you mean?
5. Is a replay demo with no live SHELDON run acceptable? We also propose dropping InsightEval, since its gold is LLM-generated and incomplete.

## 7. Risks and fallbacks

| Risk | Fallback |
|---|---|
| No credit | F1–F6 carry the paper; carry-over is presented as a design and tested with F5 |
| Scratchpad and traces wiped again | copy them on 11/21; `cs224v_traces_2026-11-02.zip` is already in the project root |
| Exclusions look like cherry-picking | F1 rule fixed before scoring, run 0 / runs 1–2 split, all-task numbers reported first |
| n=20 noise | report "within noise"; F1 has n=60 |
| Judge is not GPT-4o | 3 passes; name the judge in every table |
| F2 overruns over Thanksgiving | keep only the tasks done by 11/28 |
| P1 finishes late | paper only, not the poster |

---
Notes for caller:
- **Verified today.** I ran read-only `python3 -I` on the project files:
  - main60 has 60 tasks × 3 runs, 1 judge pass, with Opus 5.5 as the agent model (`results/nodata.main60.jsonl` "model": "claude-opus-5-5").
  - Means: no-data 0.184, Claude Code 0.164. Paired diff −0.020, bootstrap CI −0.084 to +0.040 (seed 0, 5000 resamples).
  - 8/60 tasks have a no-data mean ≥ 0.5, and 34/60 are above 0.
  - Weekdays come from Python's datetime.
- **Not verified:** the finals-week paper deadline, whether P1 fits in $20 with the new probe settings, and whether QRData-Verified is obtainable.
- **Saved draft:** /private/tmp/claude-501/-Users-joey-VScode-StanfordCS-CS-224V-project/f13c3900-94d7-4178-9710-854de3877e9a/scratchpad/nov20/plan_riskmin.md. I modified no project files.
- **Length:** about 1,030 words of prose. The raw `wc -w` count of 1,232 includes table pipes.