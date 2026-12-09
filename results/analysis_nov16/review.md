# SHELDON error-analysis spot-check

**Scope:** I had no shell, so I could not rerun the data checks (statsmodels fits, PCA, the −0.9568 logit, CSV counts). Those stay unverified unless SHELDON's own workflow text or a Claude Code answer reports the same number. Everything else was read from the files: every score, n_gold_sub/n_gen_sub, variable count, relation letter and quoted phrase, checked against `pertask.json` and the p1/p2/p3 score logs. All pertask means recompute correctly.

## Losses

1. **introduction_pathways-0-2: CORRECT (fix_idea only).**
   - Verified: scores, the 2/2/4 splits, var 3/3/3, 3/4/3, 3/4/3, rel B/B/A, the prior's 0.429/1/1, and both judge quotes.
   - Wrong: "move them to the workflow field, which the judge does not split." `judge.py:67-86` passes the workflow to the sub-hypothesis splitter ("only use the information present in the hypothesis and the workflow"). Line 189 also passes it to the var and rel judgments as WorkflowB.
   - Corrected statement: moving the clauses into the workflow may reduce splits, but the judge still reads them. Also, the prior was scored with `workflow: "none"` and the final with a 6-step workflow, so the 0.81-vs-0.226 gap is not only about the length of the answer text.
2. **nls_ses-3-0: ACCEPT.** All 6 relation calls are C with var 3/3/3. Opus runs 1–2 say "small and not statistically significant". Claude Code reports "p = 0.75".
3. **requirements-7-0: ACCEPT, one small fix.** A 0.569pp-wide CI at p≈0.17 implies about 67,000 observations, not "thousands". The 416/2604 figure is unverified; SHELDON's own denominator was 2328.
4. **worldbank_education_gdp-1-0: CORRECT (category).** The numbers are right: rc=0, two `match: false`, context "Developing countries: two groups", and Claude Code's "Pearson r = -0.48".
   - Corrected statement: the primary cause should be bad_gold, with scope_mismatch and overrode_correct_prior secondary. That is the rule already applied to nls_incarceration-9-0 and introduction_pathways-3-2.
   - Evidence that a faithful answer also scores 0: Claude Code had rc=1.0 in all 3 runs and still got HMS 0.
5. **worldbank_education_gdp_indicators-3-0: ACCEPT (numbers); category should change.** Var 3/4/2, 4/5/3, 3/4/2 with rel C in every pass is verified. But the evidence field itself says a faithful answer "would still likely be rated C", and Claude Code scored 0. Mark bad_gold as co-primary with analysis_choice.
6. **introduction_pathways-3-2: CORRECT (minor).**
   - `data_analysis_made_it_worse` should be "no", not "unclear". The score went 0→0, and worldbank_education_gdp_indicators-3-0 and nls_ses-8-1 use "no" for the same pattern.
   - The quote "negligible and non-significant for every urban metric… all p > 0.45" comes only from Claude Code run 0. Run 1 opens with "elevation moderates the urban effect", adds that the interaction is "not statistically significant (quasi-binomial p~0.57)", and still got C. That supports the judge-inconsistency point. The "more specific, not more general" quote is verified.
7. **meta_regression-0-3: ACCEPT.** The 0.1875/0.25/0.5 breakdown is verified, as are Opus run 1 (A, A) and Claude Code run 2's "0.50 to 0.24".
8. **nls_incarceration-9-0: CORRECT.** "Run 0 got 'B) similar but general' (0.5)" is wrong. In `nodata.main60.scores…jsonl` line 106 the judge gave var 3/3/3 and "A) very similar". The 0.5 is that A divided by n_gen_sub=2.
   - Corrected statement: Opus got relation A in all 3 runs, and run 0 lost half its score to length.
   - The nodata_sonnet46 "B in all 9 cells" claim is verified.
9. **nls_ses-8-1: ACCEPT.** Verified: var 2/6/2 in every pass, nodata_sonnet46 B in 4 of 9 cells, Claude Code B/C/B with F1 0.44 and 0.5, and workflow step 8's "significant race×SES interaction". The −0.9568 reproduction is unverified.
10. **archaeology-17-0: ACCEPT, two small fixes.** In p2 the judge used var 4/6/3 (the first of two JSON blocks in the raw output), not 4/7. And Claude Code has pass 1 only, not "3 passes each".

## Wins

1. **nls_raw-3-0: ACCEPT, one clarification.** Opus's 0.044 comes from run 2 in p2 (0.4). Run 2 is not the "race effects reverse" run; that is run 0, which scored 0/0/0.
2. **meta_regression_raw-4-0: CORRECT (minor).** "The same text as SHELDON's prior" should be "the same 2-3 / 4-6 ranges in runs 0–1". Run 2 says "5-10+".
3. **requirements-6-0: CORRECT (quote).** "names a different set of formats" does not appear in any log. The p1 prior explanation actually reads "applies to a different set of variables". The same-four-formats claim is verified for the final, the prior and all three nodata_sonnet46 runs. Run 2 still got C in all 3 passes.
4. **meta_regression-0-2: ACCEPT.**

**Omitted tasks:**
- meta_regression_raw-17-0 is a win (SHELDON 0.071 vs nodata_sonnet46 0.049), but at noise level: only one pass, 0.214, was nonzero.
- nls_incarceration-3-4 is a loss to Claude Code (0.149 vs 0). It needs listing if Claude Code is in the comparison set.

## Early-then-wander

**Rows checked:** I checked 8 rows against the traces: archaeology, plants, meta0, metaraw, nls_raw, nls_ses, req and wb3.
- Event indices are 0-based.
- Calls-then and total tool counts match on all 10 tasks.
- Final pass-1 scores and 3-pass means match, except plants, whose 3-pass mean is [0.333], not [0.334].

**Row and verdict items needing changes:**
- **nls_ses row: CORRECT (mechanism).** The candidate scores do not support "swapping the gold's numbers for standardized ones":
  - h1 carried the gold-equivalent ORs ("OR ≈ 1.56… 1.65") and scored 0.0.
  - h4, with standardized ORs 1.39/1.45, also scored 0.0.
  - h3, which has no "does not differ significantly" clause, scored 0.25.
  - The session-prior final kept 1.56–1.65 and scored 0/0/0.

  The loss tracks the "does not differ significantly between genders" clause, not the switch to standardized ORs.
- **archaeology row: ACCEPT.** One precision fix: −0.340 is the 2200–1800 BCE mean, which excludes 1700, and comes from a standardized PCA. The "OBA 0.695" figure is verified.
- **Verdict 1: CORRECT.** In session mode 6 of 10 tasks have all candidates at 0, not "the same five". requirements-7-0 is the sixth (session candidates 0/0/0).
- **Verdict 2: ACCEPT.**
- **Verdict 3: CORRECT.** "On 6 tasks the budget left 0 calls" fits neither reading.
  - Round-1 comparative analysis came back empty on 3 tasks: archaeology (2 calls, 0 observations), nls_raw and req. It produced observations on the other 7.
  - Round-2 comparative analysis was empty in every second round I checked (meta0, nls_ses, incarceration, wb3), and plants' round 2 had none at all.
  - Fix: state which round.
- **Verdict 4: ACCEPT** the numbers. The nls_ses cause changes as described above.
- **Verdict 5: ACCEPT** the arithmetic (1.472/10 = 0.147 and 1.806/10 = 0.181). Label it an oracle upper bound: picking the best candidate uses the gold, and the candidate scores are single-pass.
- **Scope caveat:** this table is the staged run, not the SHELDON system in the loss/win tables. On nls_raw every staged and session candidate scored 0, yet the session-prior final scored 0.458. So "generation is the bigger problem" applies to staged and session mode, not to the presented system.

## Worked example

**ACCEPT.** The arithmetic holds: F1 = 1.5/1.75 = 0.8571, then 0.8571/3 = 0.2857. The stored row (`sheldon.sonnet46.scores…jsonl` line 4) matches, as do var 3/4/3, rel A, the single context call (consistent with the short-circuit at `judge.py:226`), and the "Unintentional pathway (implicit…)" quote.

**Suggestions:**
- Label it as staged SHELDON. The session-prior final is the system shown in the loss table. Its p1 score is also a useful example: 0.25, with n_gen_sub 2 and rel B.
- Mention that the same staged text was split 3/2/3 across passes, scoring 0.286/0.429/0.286.
- The hypothetical 0.857/1.0 assumes the workflow is unchanged, but the judge reads the workflow too.

## Counts and conclusions that must change

1. Session mode has all candidates at 0 on 6/10 tasks, not "the same 5".
2. nls_ses: the loss is the "no significant gender difference" framing, not the standardized ORs. This applies to the early-then-wander row and verdict item 4.
3. Primary causes, with the bad_gold rule applied consistently: bad_gold 5 (req-7-0, plants-3-2, inc-9-0, archaeology, wb1), or 6 if wb3 counts. Then too_specific 1, overrode_correct_prior 1, scope_mismatch 1, analysis_choice 1–2.
4. `data_analysis_made_it_worse=yes` applies to 5/10 losses, and in 3 of those 5 the gold cannot be reproduced from the data. plants-3-2 becomes "no".
5. Only 1 of the 4 listed wins (nls_raw) comes from the data analysis. Add meta_raw-17-0 as a noise-level win, and nls_incarceration-3-4 as a loss to Claude Code.
6. archaeology-17-0 is a tie with Opus (0.208 vs 0.212). meta-0-3 ties nodata_sonnet46 (0.312 vs 0.325) and loses only to Opus and Claude Code. On heldout, SHELDON's scores are 3-pass means while Opus and Claude Code have 1 pass.
7. The plants-0-2 fix must not claim the workflow is exempt from judging.
8. Opus on nls_incarceration-9-0 got relation A in 3/3 runs.

**Verdict: REVISE.** Apply items 1–3 first: they change the presented conclusions. The rest are wording and labeling fixes.

I also added an evaluator memory note: `/Users/joey/.claude/agent-memory/evaluator/discoverybench-hms-error-analysis-checks.md`.