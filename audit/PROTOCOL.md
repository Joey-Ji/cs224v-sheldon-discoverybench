# Gold audit protocol (pilot)

**Questions:**
1. Is each DiscoveryBench gold hypothesis **well-posed** against the data the agent is given?
2. For a selected set of golds, is the gold **supported** by that data?

This protocol is fixed before any real data is analysed. Later changes go under
[Deviations](#deviations) with a date and reason.

## Stage 1: well-posedness checklist
**Scope:** the 10 tasks selected for Stage 2 (see [Task selection](#task-selection)). Every gold is
checked before any statistics are run.

**Inputs:** the query, the gold, the task metadata and the data's column list. No statistics are run
and no agent answers are used. Each row is drafted with evidence (a quote or column name) and verified
by a team member.

| # | Check | Fails when… |
|---|---|---|
| C1 | **Variables exist:** every variable the gold names is in the data | a named variable has no matching column |
| C2 | **Unambiguous mapping:** each named variable matches exactly one column | several columns could be meant, or only an approximate one exists (e.g. GDP named, GNI given) |
| C3 | **Testable claim:** it states a direction, comparison or value | it says only "there is a relationship" or "differs" |
| C4 | **Coverage:** the stated population and period are in the data, with ≥ 10 rows | a stated subset or period is missing or thinner than 10 rows |
| C5 | **Internally consistent:** the gold contradicts neither itself nor its query | it contradicts itself or the query |
| F1 | *Flag:* numbers that depend on an unstated model | e.g. "coefficient of 0.22" |
| F2 | *Flag:* causal wording on observational data | e.g. "leads to", "enhances" |

**Verdict per gold:**
- **well-posed:** passes C1–C5;
- **underspecified:** fails only C2 or C4;
- **ill-posed:** fails C1, C3 or C5.

Flags are reported but don't change the verdict. Results go in `audit/checklist.md`.

## Stage 2: statistical check
### Task selection
1. Pool: `subsets/main60.jsonl`.
2. Keep golds that make one directional claim between two variables or two groups. Stated numbers
   are ignored; only the direction is tested. Excluded: claims whose core is a specific number,
   an interaction, a peak or date, or a derived score such as a principal component.
3. Count each distinct gold once. Where a gold appears in several tasks (same sentence, different data
   version or query), pick one task with seed 224. The exception is the labour-force chain gold, where
   `worldbank_education_gdp_indicators-3-0` is chosen deliberately: it is the task that prompted this
   audit.
4. Golds that Stage 1 rates **ill-posed** are not tested. **Underspecified** golds are tested, with the
   spec's mapping choice reported as a caveat.

| Type | Task | Gold claim (direction tested) |
|---|---|---|
| Time series | worldbank_education_gdp-1-0 | education spending → GDP per capita, positive |
| Time series | worldbank_education_gdp_indicators-3-0 | spending → labour force → GDP per capita, both positive |
| Time series | worldbank_education_gdp-4-0 | labour productivity → export growth, positive |
| Association | introduction_pathways_non-native_plants-1-0 | urban land use ↔ share of gardening-introduced plants, positive |
| Association | meta_regression-0-0 | effect size: original > replication, in both fields |
| Association | meta_regression_raw-4-0 | Experimental Economics authors per study: replication > original |
| Association | meta_regression_raw-3-2 | citations of original studies: Psychology > Experimental Economics |
| Association | meta_regression_raw-5-1 | Psychology author citations: original > replication |
| Association | nls_incarceration-10-0 | median wealth from 1985: white > Black and Hispanic |
| Association | nls_incarceration-11-0 | 1985 median wealth among ever-incarcerated: male > female |

The three time-series tasks all come from one World Bank dataset.

### Specs
One YAML file per task (`audit/specs/<task_id>.yaml`) gives the claim's columns, direction, subsets
and controls. A gold that names a chain (spending → labour force → GDP) becomes one claim per link.
A spec also sets a `causal_wording` flag when the gold uses causal language about observational data.
Specs are drafted from the query, gold, metadata and data, never from agent answers. A team member
approves each spec before it runs.

### Analyses
Every test is two-sided with α = 0.05. An analysis that has fewer than 10 rows is skipped. Each type
has one **primary** analysis, which decides the verdict. The others are **robustness checks** that can
only add a "fragile" flag.

| Type | Primary | Robustness checks |
|---|---|---|
| **Time series** (per subset) | Trend: OLS Y ~ X + year | Levels: Pearson r(X, Y). Differences: Pearson r(ΔX, ΔY). Lag 5: OLS Y(t+5) ~ X(t) + year. Lag 10: OLS Y(t+10) ~ X(t) + year. |
| **Association** (a group difference uses a 0/1 group variable as X) | Spearman rank r | Pearson r. OLS Y ~ X + spec controls (skipped if there are none). Logs: the OLS on log values, only if Y is positive and skewed (skewness > 1). Trimmed: the OLS without rows outside the 1st–99th percentile of Y. When a spec has no controls, Logs and Trimmed use OLS Y ~ X. |

What each analysis tests and why it is included:

**Time series**
- **Trend (primary):** a regression of Y on X with year as a second predictor. X's coefficient
  measures how X and Y move together beyond their shared trend over time. It is the primary analysis
  because the World Bank series all drift over time.
- **Levels:** do X and Y rise and fall together across years? It's the simplest check, but two
  series that both drift over time correlate strongly even when unrelated.
- **Differences:** correlates the year-on-year changes: in years when X rose more, did Y also rise
  more? This is a strong guard against coincidental shared trends.
- **Lag 5 / Lag 10:** relates X now to Y 5 or 10 years later, with year as a predictor. It allows for
  effects that take time, such as education spending paying off in later output.

**Association**
- **Spearman rank r (primary):** how consistently Y rises with X, using only the order of values, so
  it isn't driven by a few extreme values. For a group variable, it is close to a Mann–Whitney test,
  which suits claims about medians. It is the primary analysis because many of these variables (wealth,
  citations) are heavily skewed.
- **Pearson r:** how closely X and Y follow a straight-line relationship. For a 0/1 group variable,
  this is equivalent to comparing the two group means.
- **OLS with controls:** a regression of Y on X plus other variables that could explain both, such as
  sex or race. It tests whether X still matters once those are held fixed.
- **Logs:** repeats the regression on log values. Skewed variables like wealth or citations are better
  compared in relative terms, and logs stop the largest values from dominating.
- **Trimmed:** repeats the regression without the most extreme 1% at each end of Y, to check that a
  handful of outliers isn't creating the result.

The analyses run in `audit/run_audit.py`. The script is deterministic and calls no LLM. It must first
pass the synthetic tests in `audit/tests/`: a real effect, no effect, two unrelated trending series,
and a gold with its direction flipped.

### Verdicts
**Per analysis:**
- **supports:** significant in the claimed direction;
- **contradicts:** significant in the opposite direction;
- **neutral:** not significant;
- **skipped:** fewer than 10 rows, or not applicable.

**Per claim and subset:**
- The **primary** analysis decides the verdict:

  | Primary result | Verdict |
  |---|---|
  | supports | reproduces |
  | contradicts | contradicted |
  | neutral | unsupported |
  | skipped, or a required column missing | untestable |

- **Fragile** flag: set when fewer than half of the non-skipped robustness checks give the same
  result as the primary.

**Combining:** the weakest subset sets a claim's verdict, and the weakest claim sets the task's
verdict. Order from weakest: contradicted, unsupported, reproduces. Untestable subsets are dropped,
with a note.

## Report (`audit/REPORT.md`)
- **Stage 1:** the verdict for each of the 10 golds, with the failed checks and evidence.
- **Stage 2:** for each task, every analysis result, the verdict and flags. Also how many tasks
  reproduce. If all of them do, the 95% upper bound on the failure rate is still about 30%.
- **Limitations:**
  - "contradicted" means not supported by the provided data, not that the source study was wrong;
  - how the gold was derived is not published;
  - the time-series tasks all come from one dataset;
  - only directional golds are tested in Stage 2.

## Not in this pilot
- Comparing agents or their HMS scores.
- Statistical checks of golds that are numeric, interaction or peak claims.
- Checking golds against their source papers.

## Deviations
1. **2026-11-21, found while writing specs, before any analysis was run.**
   - **Problem:** analyses 4 and 5 for associations (Logs, Trimmed) were defined as variants of
     analysis 3, which is skipped when a spec has no controls. Most specs have no controls, so they
     would be left with only Pearson and Spearman.
   - **Clarification:** when a spec has no controls, analysis 3 is skipped, because it would just
     repeat Pearson. Analyses 4 and 5 then use OLS Y ~ X.
   - **Definition:** "skewed", for the Logs analysis, means skewness > 1.
2. **2026-11-21, before any analysis was run.**
   - **Added Stage 1,** a well-posedness checklist on the same 10 tasks. Writing the specs showed that several
     golds underdetermine their own test: a named variable is missing from the data, several columns
     fit one variable, or reported numbers come from an unstated model.
   - **Simplified Stage 2:**
     - one primary analysis per type decides the verdict, and the others only set a fragile flag;
     - this replaces the 60% majority rule and the "fragile" verdict;
     - ill-posed golds are not tested.
3. **2026-11-21, after the results (post hoc).**
   - **Question raised in review:** is education spending as % of GNI the right measure?
     `audit/metric_check.py` reruns the spending claims with spending in $ per person (share ×
     GNI per capita).
   - **Finding:** both spending claims reverse direction under the $-per-person measure. Neither
     measure is a clean test:
     - % of GNI has GNI as its denominator, which pushes results towards negative;
     - $ per person has GNI as a factor, which pushes them towards positive. A shuffle test shows its
       levels correlation is entirely built in.
   - **Change:** these two claims are reported as **untestable (measure-dependent)**:
     - `worldbank_education_gdp-1-0`, task verdict contradicted → untestable;
     - link 1 of `worldbank_education_gdp_indicators-3-0`, reproduces → untestable.
   - **Unchanged:** link 2 (labour force → GNI) does not involve spending, so that task stays
     contradicted. The script's output in `results/audit/` is kept as originally produced.
4. **2026-11-21, after the results (post hoc): review of the audit.** The checks are in
   `audit/followup_checks.py`.
   - **`meta_regression_raw-3-2`, unsupported → weak pass.** The gold's Psychology figure (84) is the
     mean for the RPP project only. The spec had defined Psychology as all Social and Cognitive
     studies. Under the gold's reading its numbers reproduce, though the difference is not
     significant.
   - **`nls_incarceration-10-0`, cause identified.** The raw NLS file has no 1996 wealth value for 53%
     of white respondents, and the processed file has $0 for 43% of them. The verdict on the provided
     data is unchanged.
   - **`worldbank_education_gdp_indicators-3-0`, link 2.** The shipped participation rate stands in
     for the paper's total labour force, so "contradicted" applies to the shipped variable only.
   - **`introduction_pathways_non-native_plants-1-0`.** All 9 urban measures were checked: none is
     positive for the proportion, and all are positive for the count. The verdict is unchanged.
   - **Interpretation:** each failure traces to data preparation. The audit shows a mismatch between
     golds and provided data, not that golds are wrong about their source studies.
   - **Independence:** the 10 tasks come from 5 datasets, so no benchmark-wide failure rate is
     reported.
