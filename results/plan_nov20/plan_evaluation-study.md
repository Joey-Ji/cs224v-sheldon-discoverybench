# Plan: evaluation study (draft, about 1,080 words)

## 1. Thesis

**Title:** *What Does DiscoveryBench Measure? Agents, No-Data Guesses, and Golds You Cannot Derive*

On our 20 tasks, SHELDON (session+prior+condense) scores 0.194 HMS. The no-data Sonnet 4.6 baseline also scores 0.194, and Claude Code with data scores 0.178. Two independent sources point to the benchmark as the main cause: DSGym found that withholding data cost DiscoveryBench only 44.4% of its performance, and DataSTORM (App. D) could not verify gold computations.

**Contributions:**
- **(C1) A pre-registered audit of DiscoveryBench.** It combines a no-data shortcut filter with a gold-reproducibility check on all 60 tasks in main60. So far 5–6 of 20 golds are not derivable (`results/NOTES-2026-11-16.md:65`).
- **(C2) A judge probe.** It measures how HMS scores vague-but-agreeing answers against precise-but-contradicting ones, plus the penalty for extra claims (`NOTES-2026-11-16.md:148-170`). No prior paper covers this (Investigation 3, item 11).
- **(C3) A coded failure taxonomy for agents and benchmarks.** It also re-tests SHELDON against no-data on a clean set chosen before the run.

## 2. Experiments

| id | What | Hypothesis | $ / hours | Owner | Depends | Result that changes the story |
|---|---|---|---|---|---|---|
| E0 | Write the filter rules and decision rules to `results/PREREG.md` and commit them before E5 | – | 0 / 2h | Joey | – | – |
| E1 | Bring every system to 3 judge passes. Opus no-data (held-out) and all Claude Code runs have only pass 1 (`NOTES-2026-11-06.md:31-32`) | The rankings in Section 1 hold across passes | 0 / 1h + machine time | Joey | – | SHELDON drops clearly below no-data |
| E2 | Gold audit of the 40 untouched main60 tasks. Claude Code writes a reproduction script, then a human confirms. Both coders audit 10 shared tasks to compute kappa. Tasks are flagged for "metadata names absent series" or "not reproducible" | Undervivable golds are common, not specific to the pilot | 0 / P 8h, J 3h | Patrick (lead) | E0 | Fewer than 4 of 40 flagged: the "half of losses come from the benchmark" claim shrinks to the pilot |
| E3 | DSGym-style shortcut filter on main60. Up to 5 no-data models via the claude CLI; a task is dropped if 3 or more score HMS ≥ 0.5. Existing Opus no-data and Claude Code runs on main60 (3 runs each, `results/nodata.main60.jsonl`, `claude.main60.jsonl`) give 2 models for free | No-data solves a large share | 0 / 3h | Joey | E0 | Under 10% shortcut-solvable: drop the "no-data ties" headline |
| E4 | Judge probe. For 10 golds, write 4 variants each (exact, vague-agreeing, precise-contradicting, exact plus 2 true extra claims) and score each 3 times | Vague-agreeing ≥ 0.5 > precise-contradicting ≈ 0; extra claims divide the score | 0 / 4h | Joey | – | No gap: C2 is cut |
| E5 | SHELDON on 10 clean tasks (passing E2+E3) drawn from the 40, 3 passes, against no-data and Claude Code. Write the run folder to the project, not `/tmp` | With flawed tasks removed, using the data helps (post-hoc result so far: +0.040, CI −0.046 to +0.139) | ~$20 / 3h | Joey | E2, E3, credit | CI excludes 0: the story becomes "the benchmark hides the agent's value" |
| E6 | Optional second $20: funded round 2 on pilot10 (`explore_probe_calls: 10`, `candidate_analysis_probe_calls: 6`), Investigation 1, Run 1 | The 40-call cap, not lost artifacts, limits SHELDON | ~$20 / 3h | Joey | credit | New gold-matching candidates in round 2 on 2 or more of the 5 tasks where it was never proposed |
| E7 | Second benchmark: QRData (exact match ±3%), 40 questions, no-data vs Claude Code. QRData-Verified availability is unverified | The no-data problem is general | 0 / P 6h | Patrick | – | No-data ≪ with-data: the problem is DiscoveryBench-specific |
| E8 | Code every SHELDON answer (20 + E5) into categories: never proposed, merged, significance overrides direction, scope mismatch, mechanical construct, lag search. Two coders | – | 0 / 4h each | Both | E5 | – |

I recommend skipping the carry-over run (Investigation 1, Run 2). In the staged traces round 2 never ran meaningfully, so carry-over has nothing to act on, and the run costs $20 that E5 needs more.

## 3. Timeline

- **Fri 11/21:** mentor meeting, then commit E0; start E1 and E3 as background jobs.
- **Sat 11/22:** Joey does E4. Patrick starts E2 and E7.
- **11/23–27 (Thanksgiving):** only background jobs, plus Patrick's E2 audit at his own pace. Run E5 when E2 and E3 are done and credit has arrived, ideally 11/26.
- **11/28–29:** E8 coding, kappa, figures.
- **11/30:** poster draft and demo video.
- **12/1:** print the poster, rehearse the 60-second talk.
- **12/2:** talk and poster.
- **Finals week:** paper plus README. The exact due date is not in the context file; I did not verify it.

## 4. Poster, 60-second talk, demo

**Talk:**
1. Hook: "A model that never sees the data ties the data agent."
2. The education case: the gold says spending raises GDP, but the shipped data gives r = −0.48. SHELDON gets 0, while the prior alone gets 1.0 on 1-0.
3. Three numbers: share of tasks shortcut-solvable, share of golds not derivable, the judge's vague-vs-precise gap.
4. Clean-set result.
5. Recommendations for agents (tautology check, lag-search correction, direction before significance) and for benchmarks (shortcut filter, reproduction scripts).

**Poster panels:** setup / audit funnel (60 → clean) / judge probe bar chart / SHELDON trace (best candidate at calls 7–14 of 40, round 2 starved) / failure taxonomy / recommendations.

**Demo:** a screen recording of `harness/audit_task.py <task_id>`, a small new script (about 80 lines) that wraps existing judge and run calls. It prints the no-data score, the reproduction attempt, and the flags. The video replays it on worldbank_education_gdp_indicators-3-0 and nls_incarceration-9-0, where the 1996 gold uses the 1985 figure.

## 5. Paper outline

- **Abstract / Intro:** the ties from Section 1; C1–C3.
- **Related work:** DiscoveryBench, DSGym, DataSTORM, InsightEval, BLADE, QRData (Investigation 3).
- **Core ideas:**
  - HMS anatomy (`NOTES-2026-11-16.md:10,148-163`)
  - the audit protocol (E0, E2, E3)
  - SHELDON architecture and state passing (Investigation 1(a))
- **Results:**
  - Table 1 (20 tasks, 3 passes, E1)
  - audit funnel (E2, E3)
  - judge probe (E4)
  - clean-set comparison (E5)
  - QRData (E7)
  - post-hoc exclusion, clearly labelled as such
- **Analysis / learned:**
  - the trace findings (oracle selection 0.129 → 0.147; 4/5 finals worse than the best candidate)
  - the education case study (Investigation 2 tables)
  - SES × sex odds ratios = exp(gold coefficients)
  - E8 taxonomy
- **Future work:** carry-over and funded round 2 (E6 or proposed), BLADE-style "valid alternative analyses" scoring.
- **Appendix:** prompts, the condense rewrite, per-task table (`results/analysis_nov16/pertask.json`), audit sheets.

## 6. For Harshit on 11/21

1. Is an evaluation-study paper acceptable as "foundational methodology"? Should E6 be the only SHELDON-improvement result?
2. Credit: is the $50 confirmed, and when? Can we get the 3x-faster version (`configs/med5_sweep/med50_codexround_schema_message.yaml`)?
3. Judge: can we get official GPT-4o access, or is a 3-pass Sonnet 5.5 judge defensible?
4. Is DataSTORM (Liu et al., no "George" in the author list) the paper he meant?
5. Second benchmark: confirm dropping InsightEval (its gold is LLM-generated, with no code) in favour of QRData. Should the gold flaws be reported to the DiscoveryBench authors?

## 7. Risks and fallbacks

- **No credit:** drop E5 and E6. Rebuild C3 from the existing 20 tasks plus the main60 no-data and Claude Code runs, which are free. The story stays "benchmark critique".
- **Fewer than 10 clean tasks among the 40:** the pre-registered fallback is to add clean tasks from the other 199 test tasks outside main60, with E3 only.
- **Audit subjectivity:** use the kappa on 10 shared tasks, and a reproduction script for every flag.
- **n = 10 too small:** pre-register that E5 is descriptive unless its CI excludes 0. Report the CI either way.
- **Judge mismatch with GPT-4o:** state the limitation, and show E4 effects across the 3 passes.
- **Traces lost again** (memory note on SHELDON trace storage): write E5 and E6 output into the project.

**Not verified:** QRData-Verified availability; whether DSGym used the same split; the paper due date; the cost of running SHELDON on QRData.