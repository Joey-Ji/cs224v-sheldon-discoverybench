# Gold audit: pilot report

The method is in [PROTOCOL.md](PROTOCOL.md), Stage 1 is in [checklist.md](checklist.md), and the
specs are in `specs/`. Each task's full results, with every analysis, estimate, p-value and n, are in
`results/audit/<task_id>.json`. [README.md](README.md) has the reproduction commands and their output.

## Summary
**5 of 10 golds can't be reached from the data provided, and each failure traces to how the data was
prepared.** The audit does not show that any gold is wrong about its source study.

The table gives the verdict from the pre-registered script and the reading after two post-hoc reviews
(Deviations 3 and 4 in the protocol).

| Task | Stage 1 | Script verdict | After review | Cause |
|---|---|---|---|---|
| meta_regression-0-0 | well-posed | reproduces | reproduces | |
| meta_regression_raw-4-0 | well-posed | reproduces | reproduces | |
| meta_regression_raw-5-1 | well-posed | reproduces | reproduces | |
| nls_incarceration-11-0 | well-posed | reproduces (fragile) | reproduces | |
| meta_regression_raw-3-2 | well-posed | unsupported | **weak pass** | spec used a wider subset than the gold |
| introduction_pathways_non-native_plants-1-0 | underspecified | unsupported | unsupported | unstated definition or model |
| nls_incarceration-10-0 | well-posed | contradicted | contradicted on the provided data | missing values coded as $0 |
| worldbank_education_gdp-1-0 | underspecified | contradicted | untestable | spending measure contains GNI |
| worldbank_education_gdp_indicators-3-0 | underspecified | contradicted | contradicted on the shipped variables | rate shipped in place of total |
| worldbank_education_gdp-4-0 | ill-posed | not tested | untestable | variable not shipped |

The 10 tasks come from 5 datasets and results cluster by dataset, so this is closer to 5 datasets
examined than 10 independent samples. No failure rate for the benchmark should be read from it.

## Per task
The primary analysis is a Spearman rank correlation for associations and a regression on X plus a
linear year trend for time series.

### Pass
- **meta_regression-0-0:** original effect sizes exceed replication effect sizes in both fields.
  - Psychology: ρ = 0.46, p < 10⁻⁷.
  - Experimental Economics: ρ = 0.33, p = 0.048.
- **meta_regression_raw-4-0:** Economics replications have more authors than the originals
  (ρ = 0.36, p = 0.03, n = 18 pairs). The gold's means, 2.7 and 3.3, match the data (2.67 and 3.28).
- **meta_regression_raw-5-1:** authors of original Psychology studies are more cited than replication
  authors (ρ = 0.48, p < 10⁻⁵⁹).
- **nls_incarceration-11-0:** among the ever-jailed, men's median 1985 wealth is $1,000 against $0 for
  women (ρ = 0.13, p = 0.02). The mean-based checks find no difference ($7,989 vs $7,516), but the
  gold's claim is about medians.
- **meta_regression_raw-3-2 (weak pass):**
  - The gold's figures (Psychology 84, Economics 80) reproduce when "Psychology" means the RPP project
    only: 84.4 vs 80.3. The spec had counted all Psychology projects, which gives 276.
  - The gap is far from significant (p = 0.91). The gold says "tend to", so it is trivially true of
    the sample but not evidence of a real difference.

### Fail
- **introduction_pathways-1-0 (unsupported):**
  - With the share of gardening plants among plots that have any non-native plants, none of the 9
    urban measures gives a significant positive relationship (ρ from −0.13 to +0.02). A binomial
    regression gives the same result.
  - With the count of gardening plants over all 632 plots, all 9 measures are strongly positive
    (ρ = 0.24 to 0.40).
  - The gold says "proportion" and reports a coefficient of 0.22 from an unstated model.
- **nls_incarceration-10-0 (contradicted on the provided data):**
  - White respondents' wealth exceeds Black respondents' in all three years, and Hispanic respondents'
    in 1985 and 1990. In 1996, the white median ($8,850) is below the Hispanic median ($16,000)
    (ρ = −0.03, p = 0.002).
  - **Cause:** in the benchmark's raw NLS file, 53% of white respondents have no 1996 wealth value,
    against 32–33% of the other groups. In the processed file, 43% of white respondents have exactly
    $0. On the raw file's non-missing values the gold holds ($42,600 vs $9,800).
  - The two files define wealth differently, so only the missing-value pattern is compared.
- **worldbank_education_gdp_indicators-3-0 (contradicted on the shipped variables):**
  - **Link 2, labour force → GNI per capita:** the participation rate falls while GNI rises
    (β = −115, p < 10⁻⁶, Lower Middle Income countries). The gold and the metadata refer to total
    labour force, which isn't shipped, so this tests a substitute.
  - **Link 1, spending → labour force:** positive with spending as % of GNI (β = 3.63, p < 10⁻⁵) and
    negative with spending in $ per person. See the next task.
- **worldbank_education_gdp-1-0 (untestable):**
  - With spending as % of GNI, it is negatively related to GNI per capita (β = −333, p < 10⁻⁴).
  - With spending in $ per person, it is positive in all five analyses.
  - Both measures have GNI built in. Shuffling the yearly spending shares leaves the $-per-person
    correlation unchanged (0.97).
  - Sub-Saharan Africa has only 5 years of GNI.
- **worldbank_education_gdp-4-0 (untestable):** the gold is about labour productivity, which isn't in
  the data.

## Observations
- **The World Bank data substitutes the paper's variables.** The metadata says the data was "created
  based on the information provided in the paper" and names the paper's variables as spending as % of
  government expenditure, GDP per capita and total labour force. The shipped data has spending as % of
  GNI, GNI per capita and labour force participation rate. All three World Bank failures follow from
  these substitutions.
- **Golds appear to be computed on subsets or processing the benchmark doesn't document.** Examples
  are the RPP-only citation figure and the 1996 wealth composite.
- **Well-posed golds on author-released data mostly hold.** All 4 meta-regression golds pass.

## Limitations
- The audit compares golds with the provided data. It can't say whether a source study was right.
- How each gold was derived is not published.
- The follow-up checks (`metric_check.py`, `followup_checks.py`) were chosen after seeing results.
- The time-series regressions don't correct for autocorrelation, so their p-values are optimistic.
- Blinding was partial: the World Bank tasks had been examined before this audit.
- Which golds counted as directional was one reader's judgement.
- 10 tasks from 5 datasets, and only directional golds.
