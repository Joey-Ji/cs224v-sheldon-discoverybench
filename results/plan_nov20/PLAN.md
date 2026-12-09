# Final-project plan for the 11/21 mentor meeting

## 1. Summary

On DiscoveryBench, a model that answers without seeing the data scores the same as SHELDON, the data-analysis agent we study. There are two causes. Many golds cannot be produced from the shipped data, and SHELDON spends its 40-call budget in round 1, then loses points assembling the final answer. The paper reports both sets of failures plus a checklist, and it needs no new credit. The most important next step is to audit SHELDON's wins and all-zero tasks with the rule we used on its losses, before reporting any task exclusion.

## 2. Where we are

Terms: HMS (hypothesis match score) is DiscoveryBench's 0–1 score, given by an LLM judge (ours is Sonnet 5.5). A "pass" is one judge scoring. "No-data" answers see only the question. "Pilot" is 10 tuning tasks and "held-out" is 10 fresh ones. "main60" is a 60-task subset that contains both.

- **20 tasks:** SHELDON scores 0.194 (pilot 0.200, held-out 0.188). No-data Sonnet 4.6 also scores 0.194 (0.183 / 0.206). Both use 3 passes (`results/NOTES-2026-11-16.md:8-9,16-17`).
- **Mixed baselines (do not average):** Claude Code with data scored 0.190 on pilot (Sonnet 4.6) and 0.165 on held-out (Opus 5.5), 1 pass each. No-data Opus scored 0.215 (3 passes) and 0.240 (1 pass).
- **main60** (3 runs per task, Opus 5.5, 1 pass): no-data scores 0.184 and Claude Code 0.164. The paired difference is −0.020 (95% CI −0.084 to +0.040). On 8/60 tasks the no-data mean is ≥ 0.5.
- **Losses:** 5 of SHELDON's 10 losses (6 counting a co-primary cause) have golds the data cannot reproduce (NOTES:65).
- **Wins:** only 1 of the 5 wins came from data analysis (NOTES:93). The req_eng-6-0 win also has a gold the data cannot reproduce (NOTES:95). The 7-task exclusion (+0.040, CI −0.046 to +0.139) was chosen after scoring and audited only losses.
- **Traces (staged mode, the only ones kept):** picking the best candidate with the gold raises pilot HMS only from 0.129 to 0.147 (NOTES:134). Answer assembly lost score on 4 of 5 tasks. Merging caused 3 of them; on SES × sex the agent kept a "no significant difference" framing (NOTES:133).
- **Budget:** about $3 is left. The last runs cost $20.57 (pilot) and $16.42 (held-out) (`results/NOTES-2026-11-06.md:54`).

## 3. What the investigations found tonight

**Data-view hypothesis (Harshit, 11/17): partly supported.** The explore stage does use tools (6–14 round-1 shell calls per task), but it looked at only 2–6 columns on 7/10 tasks. Round 2 never reused files made in round 1, and no prompt lists the workspace (`sheldon/sheldon/methods/sheldon/session.py:14,172-173`). The bigger limit is budget: round 1 used 20–41 calls, and 4/10 tasks never reached round 2. Evidence: `scratchpad/nov20/carryover/out.json`. Unverified: these are staged-mode traces only, and the column counts are heuristics.

**Education case.** The gold for worldbank_education_gdp_indicators-3-0 cannot be reproduced from the shipped CSVs. Spending vs GNI gives r = −0.48, labour-force participation falls as GNI rises (b = −115), and the metadata names series the CSVs do not contain. SHELDON correctly found that the negative link is driven by trend. Its "denominator artifact" evidence is mechanical, though: shuffled shares also give r ≈ 0.97. Its "delayed effect" (p = .047) is one of about 15 lag tests. Evidence: `scratchpad/nov20/edu/`, `results/sheldon.sonnet46.jsonl:9`. Unverified: the source paper's variables.

**Related work and InsightEval.**
- DSGym, on withholding data: "DAEval and DiscoveryBench show only 86.8% and 44.4% drops, respectively". The sentence does not say whether 44.4% is the drop or the share retained.
- DataSTORM's authors (App. D) "were unable to verify the computations underlying the gold labels".
- The 0.5 credit for broader answers is part of DiscoveryBench's own rubric. We found no paper on judges rewarding vague answers, but that does not prove none exists.
- QRData's paper already shows no-data ≈ with-data, so rerunning QRData adds little unless we can get QRData-Verified, DSGym's filtered version.
- InsightEval's gold is LLM-generated and ships without code. We judged it from the paper only.

## 4. Proposed paper

**Title:** Does the Data Matter? Failure Modes of a Discovery Agent and of DiscoveryBench

**Thesis:** No-data answers tie data agents on DiscoveryBench for two reasons. Golds that cannot be derived from the data meet a metric that gives partial credit for vague agreement, and agents misspend their budget and assemble answers badly.

**Contributions:**
1. A benchmark audit that applies one rule to every task group. Each flag gets a reproduction script, two coders score 10 shared tasks (Cohen's kappa), and a no-data shortcut filter runs on main60.
2. A failure taxonomy for SHELDON, built from its traces: budget starvation, no carry-over between rounds, merging, significance overriding direction, wrong variable, mechanical constructs, and uncorrected lag search.
3. A checklist for agents and benchmarks, each item tied to a $0 measurement.

## 5. Experiments, prioritized

| Pri | Experiment | Why | $ | Owner | By |
|---|---|---|---|---|---|
| 0 | Copy scratchpad and trace archive into the project; commit `results/PREREG.md` with the rules below | /tmp was wiped before | 0 | Joey | 11/21 |
| 0 | 3 passes for every system | Current numbers mix 1 and 3 passes | 0 | Joey | 11/23 |
| 0 | Audit the 5 wins and 5 all-zero tasks with the loss rule | Current exclusion favours SHELDON | 0 | Patrick | 11/24 |
| 1 | Shortcut filter: drop a task if run-0 no-data HMS ≥ 0.5, then compare on runs 1–2. Labelled as fixed after scoring | Does data help on the remaining tasks? | 0 | Joey | 11/23 |
| 1 | Gold audit of the other 40 main60 tasks, 10 of them double-coded | Is the flaw rate general? | 0 | Patrick | 11/28 |
| 1 | Judge probe: 10 golds × 5 variants (exact, vague-encompassing, vague-not-encompassing, precise-contradicting, exact plus 2 extras) × 3 passes | Separates rubric effects from judge error | 0 | Joey | 11/24 |
| 1 | Picker: chooses one stored candidate without the gold (`results/candidates/sheldon.{staged,session}.jsonl`) | Single answer vs merging | 0 | Joey | 11/24 |
| 1 | Direction-first and variable-check rewrites, each also applied to no-data answers as a control | Wording vs content | 0 | Patrick | 11/26 |
| 1 | Claude Code, 2 rounds × 20 tasks: round 2 gets the workspace plus `derived/MANIFEST.md`, or starts clean | Carry-over at $0 | 0 | Joey | 11/26 |
| 1 | Claude Code with and without a per-column summary of each CSV in the prompt | Narrow exploration | 0 | Joey | 11/26 |
| 1 | Re-derive 5 InsightEval insights (1 h) | Backs dropping it | 0 | Patrick | 11/22 |
| 2 | **Credit:** SHELDON pilot10, round 2 funded (`explore_probe_calls: 10`, `candidate_analysis_probe_calls: 6`) plus carry-over. Counts as helping only if a gold-matching candidate first appears in round 2 on ≥ 2 of the 5 never-proposed tasks. Report calls per stage | Harshit's ask | ~20 | Joey | launch 11/25 |
| 3 | **Credit:** the same run without carry-over | Isolates carry-over | ~20 | Joey | paper only |

If fewer than 10 tasks come out clean, draw more from the 179 test tasks outside main60 (239 test tasks in total, by my count).

## 6. Timeline

11/21/2026 is a Saturday, so confirm the meeting day.

- **11/21:** meeting, copy files, commit PREREG.
- **11/22–24:** priority-0 work, shortcut filter, judge probe, picker, InsightEval check.
- **11/23–27 (Thanksgiving):** unattended Claude Code jobs; Patrick audits about 2 h a day. The credit run goes only if credit lands by 11/25.
- **Sat 11/28:** freeze the poster numbers.
- **11/29–12/1:** poster, demo video, README tested from a clean clone. Print on 12/1.
- **Wed 12/2:** talk and poster.
- **Finals week (Dec 7–11):** paper. The course page gives no due date.

## 7. Poster, talk, demo

**Talk:** "A model that never sees the data ties a data agent on DiscoveryBench. Much of the tie comes from golds the data can't produce, under a metric that gives credit for vague answers. The rest comes from the agent spending its budget early and merging answers. Here's a checklist for both."

**Poster panels:** scores on 20 tasks and on main60 (before and after the filter); the education case; calls per stage against the cap; the judge probe; the taxonomy; the checklist.

**Demo (no credit needed):** a recorded replay of the SES × sex trace. SHELDON's odds ratios of 1.56 and 1.65 equal exp(gold coefficients), yet it answered "no significant difference". The video re-runs `harness/judge.py` live on that answer and on the no-data answer. The README also runs `edu/analyze.py` once it is copied into the project.

## 8. Decisions to get at the 11/21 meeting

1. **Framing** (benchmark and agent failures plus a checklist): we recommend yes, since it matches Harshit's 11/17 framing.
2. **Credit amount and date:** we recommend that the run with round 2 funded plus carry-over goes first.
3. **Newer SHELDON:** if it is not here by 11/24, we recommend freezing on 7fbf027 plus `patches/sheldon-discoverybench.patch`.
4. **Judge:** we recommend Sonnet 5.5 with 3 passes, named in every table.
5. **InsightEval:** we recommend dropping it after the spot check, and adding no second benchmark unless QRData-Verified is available.
6. **Logistics:** Is a replay demo acceptable? When is the paper due? Which "Data Storm" paper was meant? (DataSTORM, by Liu et al., has no author named George.)

## 9. Risks and fallbacks

- **No credit:** the free experiments carry the paper, and carry-over is tested on Claude Code.
- **Cherry-picking or a subjective audit:** one rule for all groups, a script per flag, kappa, and all-task numbers reported first.
- **Noise:** treat a result as noise unless its CI excludes 0.
- **Traces lost again:** run folders go into the project.
- **Audit overruns:** keep what is done by 11/28.

---
Notes for caller:
- **Checked against the files (read-only):**
  - NOTES-2026-11-16.md lines 8-9, 16-17, 23, 65, 93, 95, 133 and 134.
  - NOTES-2026-11-06.md:54.
  - Per-task call counts in `scratchpad/nov20/carryover/out.json`. Round 1 used 20–41 calls, and candidate analysis used 7–28.
  - Weekdays, using Python datetime: 11/17 Tue, 11/20 Fri, 11/21 Sat, 11/28 Sat, 12/2 Wed.
  - DiscoveryBench test queries: there are 239, so 179 lie outside main60. The eval-study plan's "199" was wrong.
  - `patches/sheldon-discoverybench.patch` and `cs224v_traces_2026-11-02.zip` exist.
  - `edu/analyze.py` exists only in the scratchpad, not in the project.
- **Not re-checked:** the main60 bootstrap CI comes from the risk-min plan and I did not re-run it. Also not checked: whether QRData-Verified is obtainable, and the paper due date.
- **Copy of the plan:** /private/tmp/claude-501/-Users-joey-VScode-StanfordCS-CS-224V-project/f13c3900-94d7-4178-9710-854de3877e9a/scratchpad/nov20/final_plan.md. It is about 1,350 words, not counting markdown syntax. No project files were modified.