# Gold audit protocol (pilot)

**Question:** is each selected DiscoveryBench gold hypothesis supported by the data the agent is given?

This protocol is fixed before any real data is analysed. Later changes go under
[Deviations](#deviations) with a date and reason.

## Task selection
1. Pool: `subsets/main60.jsonl`.
2. Keep golds that make one directional claim between two variables or two groups. Stated numbers
   are ignored; only the direction is tested. Excluded: claims whose core is a specific number,
   an interaction, a peak or date, or a derived score such as a principal component.
3. Count each distinct gold once. Where a gold appears in several tasks (same sentence, different data
   version or query), pick one task with seed 224. The exception is the labour-force chain gold, where
   `worldbank_education_gdp_indicators-3-0` is chosen deliberately: it is the task that prompted this
   audit.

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

## Specs
One YAML file per task (`audit/specs/<task_id>.yaml`) gives the claim's columns, direction, subsets
and controls. A gold that names a chain (spending → labour force → GDP) becomes one claim per link.
A spec also sets a `causal_wording` flag when the gold uses causal language about observational data.
Specs are drafted from the query, gold, metadata and data, never from agent answers. A team member
approves each spec before it runs.

## Analyses
Every test is two-sided with α = 0.05. An analysis that has fewer than 10 rows is skipped.

| Type | Analyses |
|---|---|
| **Time series** (per subset) | 1. Levels: Pearson r(X, Y). 2. Trend: OLS Y ~ X + year. 3. Differences: Pearson r(ΔX, ΔY). 4. Lag 5: OLS Y(t+5) ~ X(t) + year. 5. Lag 10: OLS Y(t+10) ~ X(t) + year. |
| **Association** (a group difference uses a 0/1 group variable as X) | 1. Pearson r. 2. Spearman rank r. 3. OLS Y ~ X + spec controls (not applicable if there are none). 4. Analysis 3 on log values (only if Y is positive and skewed). 5. Analysis 3 with rows outside the 1st–99th percentile of Y removed. |

What each analysis tests and why it is included:

**Time series**
- **Levels:** do X and Y rise and fall together across years? It's the simplest check, but two
  series that both drift over time correlate strongly even when unrelated.
- **Trend:** a regression of Y on X with year as a second predictor. X's coefficient measures how
  X and Y move together beyond their shared trend over time, which guards against the drift problem
  in Levels.
- **Differences:** correlates the year-on-year changes: in years when X rose more, did Y also rise
  more? This is a strong guard against coincidental shared trends.
- **Lag 5 / Lag 10:** relates X now to Y 5 or 10 years later, with year as a predictor. It allows for
  effects that take time, such as education spending paying off in later output.

**Association**
- **Pearson r:** how closely X and Y follow a straight-line relationship. For a 0/1 group variable,
  this is equivalent to comparing the two group means.
- **Spearman rank r:** the same idea, using only the order of values, so it isn't driven by a few
  extreme values. For a group variable, it is close to a Mann–Whitney test, which suits claims about
  medians.
- **OLS with controls:** a regression of Y on X plus other variables that could explain both, such as
  year. It tests whether X still matters once those are held fixed.
- **Logs:** repeats the regression on log values. Skewed variables like wealth or citations are better
  compared in relative terms, and logs stop the largest values from dominating.
- **Trimmed:** repeats the regression without the most extreme 1% at each end of Y, to check that a
  handful of outliers isn't creating the result.

The analyses run in `audit/run_audit.py`. The script is deterministic and calls no LLM. It must first
pass the synthetic tests in `audit/tests/`: a real effect, no effect, two unrelated trending series,
and a gold with its direction flipped.

## Verdicts
**Per analysis:**
- **supports:** significant in the claimed direction;
- **contradicts:** significant in the opposite direction;
- **neutral:** not significant;
- **skipped:** fewer than 10 rows, or not applicable.

**Per claim**, over its k non-skipped analyses:

| Verdict | Rule |
|---|---|
| untestable | k < 2, or a required column is missing |
| reproduces | ≥ 60% support |
| contradicted | ≥ 60% contradict |
| fragile | at least one supports, but under 60% |
| unsupported | none support, and under 60% contradict |

**Combining:** the weakest subset sets a claim's verdict, and the weakest claim sets the task's
verdict. Order from weakest: contradicted, unsupported, fragile, reproduces. Untestable subsets are
dropped, with a note.

## Report (`audit/REPORT.md`)
- A table for each task: every analysis result, the verdicts and the `causal_wording` flag.
- How many of the 10 tasks reproduce. If all 10 do, the 95% upper bound on the failure rate is still
  about 30%.
- Limitations:
  - "contradicted" means not supported by the provided data, not that the source study was wrong;
  - how the gold was derived is not published;
  - the time-series tasks all come from one dataset;
  - only directional golds are covered.

## Not in this pilot
- Comparing agents or their HMS scores.
- Golds that are numeric, interaction or peak claims.
- Checking golds against their source papers.

## Deviations
None yet.
