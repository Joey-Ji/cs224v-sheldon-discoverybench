# Gold audit: pilot report

The method is in [PROTOCOL.md](PROTOCOL.md), Stage 1 is in [checklist.md](checklist.md), and the
specs are in `specs/`. Each task's full results, with every analysis, estimate, p-value and n, are in
`results/audit/<task_id>.json`. To reproduce:
`.venv/bin/python audit/run_audit.py audit/specs/*.yaml --out results/audit`

## Summary
**4 of 10 golds are supported by the data provided.** Of the other 6, 2 are contradicted, 2 are not
supported, and 2 cannot be tested. This includes the post-hoc reclassification of
worldbank_education_gdp-1-0 (Deviation 3 in the protocol); the script's raw output in `results/audit/`
still shows its original verdict, contradicted.

| Task | Stage 1 | Stage 2 verdict | Flags |
|---|---|---|---|
| meta_regression-0-0 | well-posed | reproduces | |
| meta_regression_raw-4-0 | well-posed | reproduces | |
| meta_regression_raw-5-1 | well-posed | reproduces | |
| nls_incarceration-11-0 | well-posed | reproduces | fragile |
| meta_regression_raw-3-2 | well-posed | unsupported | |
| introduction_pathways_non-native_plants-1-0 | underspecified | unsupported | measure chosen by spec |
| nls_incarceration-10-0 | well-posed | **contradicted** | fragile |
| worldbank_education_gdp-1-0 | underspecified | **untestable** (measure-dependent; was contradicted) | causal wording |
| worldbank_education_gdp_indicators-3-0 | underspecified | **contradicted** (link 2; link 1 measure-dependent) | causal wording |
| worldbank_education_gdp-4-0 | **ill-posed** | not tested | causal wording |

With 10 tasks, the share of failing golds is uncertain: 6 of 10 has a 95% interval of roughly 26–88%.
The result is still well beyond the bar set in the protocol, which was that all 10 should hold.

## Per task
The primary analysis is a Spearman rank correlation for associations and a regression on X plus a
linear year trend for time series.

**Reproduces**
- **meta_regression-0-0:** original effect sizes exceed replication effect sizes in both fields.
  - Psychology: ρ = 0.46, p < 10⁻⁷.
  - Experimental Economics: ρ = 0.33, p = 0.048.
- **meta_regression_raw-4-0:** Economics replications have more authors than the originals
  (ρ = 0.36, p = 0.03, n = 18 pairs).
- **meta_regression_raw-5-1:** authors of original Psychology studies are more cited than replication
  authors (ρ = 0.48, p < 10⁻⁵⁹).
- **nls_incarceration-11-0:** among the ever-jailed, men's median 1985 wealth is $1,000 against $0 for
  women (ρ = 0.13, p = 0.02). It is flagged **fragile** because the mean-based checks find no
  difference: the means are $7,989 vs $7,516. The gold's claim is about medians, so the claim holds,
  but it rests on the medians.

**Unsupported** (no significant relationship either way)
- **meta_regression_raw-3-2:**
  - Psychology originals do get more citations (median 75 vs 67.5), but the difference isn't
    significant (ρ = 0.09, p = 0.31; only 18 Economics studies).
  - The gold's Economics figure of 80 matches the data's mean exactly. Its Psychology figure of 84
    doesn't match the data's mean of 276 or median of 75, so the gold may come from a different subset.
- **introduction_pathways-1-0:** the correlation between the 2009 / 500 m urban measure and the share
  of gardening-introduced plants is slightly negative and not significant (ρ = −0.11, p = 0.14). The
  gold says positive. *Caveat:* this is 1 of 9 possible urban measures, chosen in the spec before any
  analysis.

**Contradicted**
- **nls_incarceration-10-0:** white respondents' wealth exceeds Black respondents' in all three years,
  and Hispanic respondents' in 1985 and 1990. **In 1996, however, white median wealth ($8,850) is
  below Hispanic median wealth ($16,000)** (ρ = −0.03, p = 0.002).
  - Mean wealth is still higher for white respondents, so this subset is flagged fragile.
  - **Data observation:** 43% of white respondents have exactly $0 wealth in 1996, against 23% in
    1990 and 25% of Hispanic respondents in 1996. That jump looks like a processing artifact, such as
    missing values coded as 0, rather than real wealth. This is **unverified**. Either way, it is the
    data the agent is given.
- **worldbank_education_gdp_indicators-3-0:** contradicted on link 2.
  - **Link 2, labour force participation → GNI per capita:** contradicted in Lower Middle Income
    countries (β = −115, p < 10⁻⁶). Participation falls while GNI rises.
  - **Link 1, spending → labour force participation:** measure-dependent; see below.

**Untestable**
- **worldbank_education_gdp-4-0:** ill-posed. The gold is about labour productivity, which isn't in
  the data.
- **worldbank_education_gdp-1-0:** the result depends on how spending is measured (Deviation 3,
  `audit/metric_check.py`).
  - With spending as % of GNI, it is *negatively* related to GNI per capita (β = −333, p < 10⁻⁴).
  - With spending in $ per person, it is positive in all five analyses.
  - Both measures have GNI built in, so neither is a clean test. Shuffling the yearly spending shares
    leaves the $-per-person correlation unchanged (0.97), which shows it is built in.
  - The paper's measure (% of government expenditure) is not in the data. Sub-Saharan Africa also has
    only 5 years of GNI.
- **Link 1 of worldbank_education_gdp_indicators-3-0:** the same reversal. Spending is positively
  related to labour force participation as % of GNI (β = 3.63, p < 10⁻⁵), and negatively in $ per
  person. The shuffled range for the $ correlation (−0.87 to −0.76) contains the observed −0.79.

## Observations
- **Failures cluster by dataset.**
  - All three World Bank golds fail. One is ill-posed, one can't be tested cleanly because of how
    spending is measured, and one is contradicted.
  - The meta-regression golds mostly hold.
  - The two NLS golds split.
- **The World Bank data swaps the paper's variables for others.** The metadata says the data was
  "created based on the information provided in the paper". It names the paper's variables as
  education spending as % of total government expenditure, GDP per capita and total labour force.
  The shipped data instead has spending as % of GNI, GNI per capita and labour force participation
  rate. The golds may describe the paper's results on the original variables. This is not tested here.
- **Some golds' numbers match the data and others don't.** For example, the Economics citation mean
  matches exactly while the Psychology one doesn't. That suggests the golds were computed on
  particular subsets or with particular processing that the benchmark doesn't document.

## Limitations
- "Contradicted" means **not supported by the data provided**. It does not mean the source study was
  wrong.
- How each gold was derived is not published.
- Choices made in the specs, such as which urban measure, GNI for GDP, and the controls, are recorded in
  the specs. A different choice could change a verdict.
- Blinding was partial: the World Bank tasks had been examined before this audit.
- 10 tasks, and only directional golds.
