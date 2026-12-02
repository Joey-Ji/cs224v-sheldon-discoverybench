# Plan: agent-improvement angle

## 1. Thesis

**Title:** "Where a data-discovery agent loses: budget, hand-off and answer assembly in SHELDON on DiscoveryBench"

SHELDON scores the same as a no-data guess (0.194 vs 0.194 over 20 tasks). The traces show that it loses outside the analysis itself. Candidate analysis spends 39–41 of the 40 calls in round 1, so round 2 starts with no derived tables. Merging kept hypotheses lost score on 4 of the 5 tasks that had a non-zero candidate. A non-significant test overrode the observed direction. In SES × sex, SHELDON's ORs 1.56/1.65 are the exponentials of the gold coefficients, yet it answered "no significant difference".

Contributions:
1. **A failure taxonomy built from traces:** budget exhaustion, no carry-over between rounds, merging, significance overriding direction, wrong variable or population, and, from the education case, tautological constructs and lag search.
2. **Five additions that do not depend on the agent,** each ablated on SHELDON and on Claude Code:
   - fund round 2
   - carry derived tables over through `derived/MANIFEST.md`
   - answer from a single candidate
   - state the direction first in the final answer
   - check the variable and population, plus basic analysis hygiene
3. **A benchmark audit.** In 5–6 of SHELDON's 10 losses, the gold cannot be reproduced from the data. The education gold also fails under our recomputation (participation vs GNI, b=−115). We report results with a no-data filter fixed in advance, following DSGym.

## 2. Experiments

Before any run, write the measures and decision rules to `results/PREREG-2026-11-22.md`. Run folders go in the project, not `/tmp`. Every arm gets 3 judge passes (`harness/multipass_report.py`). Free arms use the Claude subscription and the free judge.

| id | what | hypothesis | $ / h | owner | dep | result that changes the story |
|---|---|---|---|---|---|---|
| F1 | Picker that chooses one candidate without the gold. `claude -p` sees the query, candidate statements and rationales, but no gold and no data. Run on `results/candidates/sheldon.{staged,session}.jsonl` (pilot only), then judge | Answering from one candidate beats merging | 0 / 4 | Joey | – | The picker closes less than half of the gap to the gold-picked best candidate (0.129→0.147, staged, pass 1, `NOTES-2026-11-16.md:134`): selection drops to a footnote |
| F2 | Direction-first rewrite, modeled on `harness/condense.py`. Input: query, answer and `workflow`. Instruction: "lead with observed direction and magnitude; significance as a qualifier". Apply to session-prior (pilot10 + heldout10), and to no-data answers as a control | Leading with significance costs relationship credit | 0 / 4 | Patrick | – | No relationship gain over the no-data control: the SES × sex case stays an anecdote |
| F3 | Variable/population check. A rewriter sees the query, the metadata column descriptions and the answer, flags drift and restates. Same no-data control | Some losses are answers about the wrong variable | 0 / 5 | Patrick | – | varF1 rises just as much on no-data answers: the gain comes from metadata leaking in, so drop F3 |
| F4 | Claude Code with data plus a checklist covering the additions: save to `derived/`, one claim, direction first, variable check, no lag search, no share×total constructs. 20 tasks × 3 runs, compared with 0.178 | The additions carry over to "any agent" | 0 / 6 | Patrick | F2, F3 wording | Δ ≤ 0 on all 20 tasks and on the 13 filtered tasks: the claim narrows to SHELDON only |
| S1 | Session-prior with round 2 funded. Set `explore_probe_calls` to 10 (default 8, `sheldon/sheldon/methods/sheldon/stages.py:165`) and `candidate_analysis_probe_calls` to 6 (default 12, `candidate_analysis.py:272`); keep `max_calls` at 40. Pilot10 | Hypothesis generation fails because round 2 never runs | ~$21 (last pilot run $20.57) / 3 | Joey | credit | More rounds complete, but there are no new gold-matching candidates on the 5 tasks where the right hypothesis was never proposed: budget is not the cause |
| S2 | S1 plus carry-over. Agents write `./derived/<name>.csv` and log each in `MANIFEST.md`. The manifest is added to the explore, candidate-analysis and comparative prompts (about 10 lines in `stages.explore_step` / `candidate_analysis.one`) | Derived tables help round 2 find new hypotheses | ~$21 / 5 | Joey | S1 | S2 counts as helping only if it beats S1 on 2 or more of those 5 tasks. If it does not, report the mentor's hypothesis as tested and not supported |
| B1 | No-data filter fixed in advance: drop a task if at least 2 of 3 no-data Sonnet runs get relationship credit (mirrors DSGym's 3-of-5 rule). Recompute every system on the remaining tasks | Gains hold on tasks that need the data | 0 / 2 | Patrick | – | Fewer than 8 of 20 tasks survive the filter: report unfiltered results as primary |

S1 and S2 together cost about $42 of the $50. No held-out SHELDON run fits in the budget, so S1 and S2 are pilot-only, and the paper must say so.

## 3. Timeline

- **Fri 11/21:** mentor meeting. Joey writes the prereg file and the S2 patch. Patrick starts F2 and F3.
- **Sat 11/22:** Joey launches S1 if the credit has landed, and runs F1.
- **11/23–11/27 (Thanksgiving):** S2 runs unattended once S1 shows round-2 observations. Patrick runs F4 in the background. All arms are judged 3 times. Little hands-on work.
- **Fri 11/28:** freeze the numbers. Make the taxonomy figure and the per-task table from `results/analysis_nov16/pertask.json` plus the new runs.
- **Sat 11/29–Mon 12/1:** poster, 60-second script, demo video, README.
- **Tue 12/2:** talk and poster.
- **12/3 through finals:** paper. Joey writes method and experiments. Patrick writes the benchmark audit, related work and the education case.

## 4. Poster, 60-second talk and demo

60-second talk:
- (10 s) "A data agent scores the same as a model that never sees the data."
- (25 s) One figure showing calls per stage per task, with round 1 using 39–41 of 40, plus the SES × sex example.
- (20 s) The table of additions with their Δ.
- (5 s) "Half of the losses have golds the data cannot reproduce."

Poster panels:
- the taxonomy
- the ablation table
- the education case: gold vs our recomputation
- the judge giving 0.5 to vague answers

Demo video (~2 min) on `nls_ses-3-0`:
- baseline round 2 reloading `./data`
- S2 reading `derived/MANIFEST.md`
- the direction-first answer next to the gold

The README gives one command per arm.

## 5. Paper outline

- **Abstract / Intro:** the 0.194 tie and the three contributions.
- **Related work:**
  - DiscoveryBench
  - DSGym: withholding data cut DiscoveryBench performance by only 44.4%
  - DataSTORM: carries an insight bank across layers, and excluded DiscoveryBench as unverifiable
  - BLADE, QRData, InsightEval, AutoDS
- **Core ideas:** the taxonomy (findings 5–6 in `results/NOTES-2026-11-16.md`, plus the per-task call table in `/private/tmp/claude-501/-Users-joey-VScode-StanfordCS-CS-224V-project/f13c3900-94d7-4178-9710-854de3877e9a/scratchpad/nov20/carryover/out.json`) and the five additions.
- **Experiments:**
  - Baselines (pilot/held-out where split): session-prior 0.200/0.188, no-data 0.183/0.206, Opus no-data 0.227, Claude Code 0.178, SHELDON's prior alone.
  - F1–F4 and S1–S2.
  - B1, and the 7-task exclusion (+0.040, CI −0.046 to +0.139), labeled as chosen after the fact.
- **What we learned / future work:** benchmark validity, the judge rewarding vague answers, low power at n=10.
- **Appendix:** prompts, the education recomputation table, and the worked HMS example (`results/NOTES-2026-11-16.md` §4).

## 6. Ask the mentor on 11/21

1. Has the $50 landed? Can we have the 3×-faster SHELDON (`med50_codexround_schema_message.yaml`)? It would leave room for a held-out run.
2. Is this framing acceptable? Do post-hoc rewriters (F1–F3) count as evidence, or must each change run inside the agent loop?
3. Which "Data Storm" paper did you mean? DataSTORM (Liu et al.) has no author named George.
4. Is the demo-video plan enough?
5. Should we stay on DiscoveryBench with B1 only, or add QRData-Verified (exact match, run with Claude Code) as a check?

## 7. Risks and fallbacks

- **Credit arrives late or short:** run S1 and S2 only on the 5 never-proposed tasks (~$10 each). Otherwise the paper rests on F1–F4 and the traces.
- **Round 2 still runs out of budget in S1:** report budget allocation itself as the finding.
- **Rewrite gains come from the judge rather than the content:** the no-data control arms in F2 and F3 catch this. Report the relationship and varF1 sub-scores, not only HMS.
- **Traces lost again, as happened by 11/16:** copy each run folder to `results/runs/` as soon as the run ends. The staged traces also survive in the project as `cs224v_traces_2026-11-02.zip`.
- **Scripts in `/tmp` overwriting each other,** as with archaeology's `/tmp/pca_summary.py`: the S2 prompt requires the relative path `./derived/`.
- **Noise at n=10:** use paired per-task tables and the decision rules fixed in advance.

---
How this was checked: the plan is about 1,010 words, a count that ignores table pipes. A copy is at /private/tmp/claude-501/-Users-joey-VScode-StanfordCS-CS-224V-project/f13c3900-94d7-4178-9710-854de3877e9a/scratchpad/nov20/plans/agent-improvement.md, and no project files were modified. I read the following myself:
- **Run costs:** in `results/sheldon.sonnet46-session-prior.jsonl` the pilot run cost $20.57 and the held-out run $16.42.
- **Probe-call defaults:** 8 and 12, at `stages.py:165` and `candidate_analysis.py:272`.
- **Config:** `cs224v_db_sonnet46_session_prior.yaml` does not override these defaults.
- **Oracle gap:** 0.129→0.147 is from the staged run, pass 1 (`results/NOTES-2026-11-16.md:134`).
- **Rewriter:** `condense.py` calls `claude -p` with the query and answer only.

Not checked:
- whether session mode respects both probe-call parameters
- whether the no-data held-out file has 3 runs per task, which B1 needs
- the finals-week deadline date
- the hour estimates, which are judgment