## Scores (1-5)

| | evaluation-study | agent-improvement | risk-minimal |
|---|---|---|---|
| (a) deliverables/dates | 4: full path to 12/2, a $0 demo script; weekdays wrong; E5 lands on Thanksgiving Day | 3: weekdays wrong (12/2 is a Wed); the demo needs S2, which needs credit | 5: flags the weekday mismatch, freezes results 11/28, tests the README from a clean clone, demo needs no credit |
| (b) mentor's 11/17 asks | 3: skips the carry-over run Harshit asked for and Joey promised | 4: S2 tests carry-over directly; no InsightEval judgment | 5: carry-over tested at $0 (F5) plus P1/P2; education panel and script; InsightEval call; checklist for agents and benchmarks |
| (c) soundness | 4: pre-registration, equal judge passes, kappa; but uses Claude Code (which sees the data) as a no-data filter model | 3: B1 filters on the baseline's own runs; S1/S2 run only on the tuning set; ablations overclaimed | 4: run-0 vs runs-1-2 split avoids regression to the mean; no second coder; "written before scoring" is false |
| (d) feasibility | 3: E5 waits on Patrick's 8h Thanksgiving audit plus credit | 2: the core result needs $42 of the $50 | 5: designed for $0 |
| (e) poster story | 4 | 3 (thin without credit) | 4 |
| **Total** | 18 | 15 | **23** |

**Winner: risk-minimal.**

## Grafts from the runners-up
1. Eval-study E1 (3 judge passes for every system, free) and E0 (commit the pre-registration file).
2. Eval-study E2 audit protocol: a reproduction script for every flag, two coders, kappa on 10 shared tasks. Risk-min F2 has no inter-rater check.
3. Eval-study E4 probe: 10 golds × 4 variants × 3 passes. Add a vague variant that does *not* encompass the gold, so rubric behaviour and judge error can be told apart.
4. Agent-improvement F1: a picker that chooses one stored candidate without the gold, on `results/candidates/sheldon.{staged,session}.jsonl` (both exist), at $0.
5. Agent-improvement F2/F3 no-data control arms; attach them to risk-min F3/F4.
6. Agent-improvement S2 decision rule (≥2 of the 5 never-proposed tasks) and its calls-per-stage figure; eval-study's fallback of drawing clean tasks from the 199 test tasks outside main60.

## Factual errors
1. **Merging.** Agent-improvement §1 and risk-min §1.2 say merging caused 4/5 losses. Per NOTES-2026-11-16.md:133, merging caused 3 of them; on SES×sex the loss came from keeping the "no significant difference" framing. The context file has the same error (finding 5).
2. **"Candidate analysis uses 39-41 of 40 calls in round 1"** (agent-improvement §1 and talk, risk-min §1.2). In `carryover/out.json`, round-1 candidate analysis used 7-28 calls and the whole round used 20-41; only 5 tasks reached ≥39. On meta_regression-0-2, round 2 used 22 calls against round 1's 20. These are also staged-mode traces (NOTES:103), not the 0.194 session system.
3. **"Claude Code 0.178"** (all plans) blends pilot Sonnet 4.6 (0.190) with held-out Opus 5.5 (0.165), single judge pass (NOTES:9,16-17). "Opus no-data 0.227" mixes 3-pass and 1-pass scores. Agent-improvement F4 compares a 3-pass arm against 0.178.
4. **Eval-study E3:** `claude.main60.jsonl` runs see the data, so they cannot count as a free no-data model.
5. **Eval-study C1 "all 60 tasks":** E2 covers 40 tasks, and of the other 20 only the 10 losses were audited (NOTES:21-27,61-65).
6. **Eval-study E1 citation:** the pass counts are at NOTES-2026-11-16.md:8-9. NOTES-2026-11-06.md:31-32 covers only the held-out rows.
7. **Eval-study C2 "No prior paper covers this":** the investigation only "found none", and the 0.5 broader-relation credit is part of DiscoveryBench's own rubric (Investigation 3, item 1).
8. **DSGym "44.4%":** the sentence I fetched reads "only 86.8% and 44.4% drops", which does not say whether 44.4% is a drop or the share retained. Quote it verbatim; do not paraphrase it as "cost only 44.4% of its performance".
9. **Weekdays.** schedule.html lists Mon/Wed classes (11/16, 11/18, 11/23, 11/25, 11/30, 12/2), so in 2026 11/21 is a Saturday, 11/28 a Saturday and 12/2 a Wednesday. Agent-improvement says "Tue 12/2", "Fri 11/28" and "Sat 11/29-Mon 12/1"; eval-study says "Fri 11/21" and "Sat 11/22". The context's "Mon 11/17" was a Tuesday.
10. **Agent-improvement "each ablated on SHELDON and on Claude Code":** only F4 runs on Claude Code, and it applies the whole checklist at once rather than ablating each item.
11. **Risk-min F1 "rule written before scoring":** main60 is already scored, and the plan quotes 8/60 from it.
12. **Agent-improvement B1 "mirrors DSGym 3-of-5":** DSGym uses five different models. Three runs of one model are correlated, and here they are also the baseline being compared.

Checked and correct:
- Main60 means are 0.184 (no-data) and 0.164 (Claude Code). I summed the 180 HMS rows in each file.
- Both main60 files are Opus 5.5.
- Probe-call defaults are 8 and 12 (`stages.py:165`, `candidate_analysis.py:272`), and session mode reads `{tag}_probe_calls` (`session.py:120`).
- Run costs were $20.57 and $16.42 (NOTES-11-06:54).
- pilot10 is a subset of main60, so "40 untouched" is right.
- The zip and the patch file exist.

Not checked: risk-min's bootstrap CI, and whether QRData-Verified can be obtained.

## What all three plans missed
1. **The audit only looked at losses.** The req_eng-6-0 win also has a gold the data can't produce (NOTES:95), and the 5 tasks where every no-data system scores 0 were never audited. So the post-hoc 7-task exclusion favours SHELDON. Audit those 10 with the same rule before reporting any exclusion.
2. **The supported half of Harshit's hypothesis gets no test.** Explore looked at only 2-6 columns on 7/10 tasks (Investigation 1). A DataSTORM-style per-column summary in the prompt can be tested at $0 in Claude Code.
3. **"The judge rewards vague answers" is partly the metric itself.** The 0.5 credit and the per-claim division are in the HMS definition. Frame it as the metric combining with golds the data can't produce, not as judge error.
4. **InsightEval is judged from the paper only.** One hour re-deriving 5 insights from the 12.7 MB dataset would back the "drop it" call.
5. **The deadline is findable.** Stanford finals are Dec 7-11, 2026 (registrar). The course page gives no specific paper date.
6. **QRData's own paper already shows no-data ≈ with-data,** so eval-study E7 and risk-min X1 add little unless they run the post-filter QRData-Verified set.

Sources: [DSGym](https://arxiv.org/html/2601.16344v1), [CS224V schedule](https://web.stanford.edu/class/cs224v/schedule.html), [projects](https://web.stanford.edu/class/cs224v/projects.html), [Stanford final exam schedule](https://studentservices.stanford.edu/my-academics/evaluations-exams-grades/final-exam-schedule).