# DiscoveryBench gold audit: what failed

We checked whether 10 DiscoveryBench gold hypotheses are supported by the data the agent is given.
**6 of 10 are not:**
- 2 are contradicted by the data;
- 2 show no significant relationship;
- 2 can't be tested with the data provided.

The method is in [PROTOCOL.md](PROTOCOL.md) and the full results are in [REPORT.md](REPORT.md).

## Reproduce
```
git submodule update --init discoverybench
python3.12 -m venv .venv && .venv/bin/pip install pandas numpy scipy statsmodels pyyaml pytest
.venv/bin/python -m pytest -q audit/tests                                       # script checks
.venv/bin/python audit/run_audit.py audit/specs/*.yaml --out results/audit      # full audit
```
Each case below also has a short check you can run on its own, followed by its output. Set the data
path first: `D=discoverybench/discoverybench/real/test`.

How to read the `run_audit.py` output: `supp`/`cont`/`neut` mean an analysis supports the gold,
contradicts it, or found nothing significant. The first analysis listed is the one that decides the
verdict.

## Failures

### 1. worldbank_education_gdp-4-0: the gold's variable isn't in the data (untestable)
- **Gold:** "As labor productivity increases, it positively impacts … growth of exports."
- **What's wrong:** there is no labour-productivity series in the data.
```
.venv/bin/python -c "import pandas as pd; print(pd.read_csv('$D/worldbank_education_gdp/worldbank_education_gdp.csv')['Series Name'].dropna().unique().tolist())"
```
```
['GNI per capita (constant 2015 USdollar)', 'Adjusted savings: education expenditure (percentage of GNI)',
 'Exports of goods and services (annual percentage growth)', 'School enrollment, primary (percentage gross)',
 'School enrollment, secondary (percentage gross)', 'Labor force participation rate, total (percentage of total population ages 15+) (modeled ILO estimate)']
```
(Output wrapped across lines.)

### 2. worldbank_education_gdp-1-0: the answer depends on how spending is measured (untestable)
- **Gold:** education expenditure has a positive relationship with per capita GDP.
- **What's wrong:** the result flips with the spending measure, and both available measures have GNI
  built in.
  - **% of GNI** (the shipped measure) divides by GNI, which pushes the result negative.
  - **$ per person** multiplies by GNI, which pushes it positive. Shuffling the yearly spending shares
    still gives a 0.97 correlation, so that correlation is built in.
  - The paper's measure, % of government expenditure, isn't in the data.
- The data also has GNI, not GDP.
```
.venv/bin/python audit/metric_check.py
```
```
worldbank_education_gdp-1-0: spending -> gni_pc, LMC, 1975-2015
  % of GNI      trend cont (p=4e-05)  levels cont (p=0.001)  differences neut (p=0.6)  lag5 cont (p=0.009)  lag10 neut (p=0.7)
  $ per person  trend supp (p=1e-09)  levels supp (p=2e-25)  differences supp (p=0.002)  lag5 supp (p=2e-06)  lag10 supp (p=0.0002)
  levels r($ per person, gni_pc) = 0.97; with shares shuffled: 95% range 0.95 to 0.98
```

### 3. worldbank_education_gdp_indicators-3-0: the second link runs backwards (contradicted)
- **Gold:** spending → larger labour force → higher per capita GDP.
- **Link 2 (labour force participation → GNI per capita):** reversed. Participation *falls* from 57.1%
  to 55.5% between 1991 and 2015 while GNI per capita doubles (β = −115, p < 10⁻⁶).
- **Link 1 (spending → participation):** reverses with the spending measure, as in case 2, so it can't
  be tested cleanly. The second block of `metric_check.py` output shows this.
```
.venv/bin/python audit/run_audit.py audit/specs/worldbank_education_gdp_indicators-3-0.yaml --out /tmp/a
```
```
    link2_labour_gdp         SSF                      untestable   trend=skip levels=skip differences=skip lag5=skip lag10=skip
    link2_labour_gdp         LMC                      contradicted trend=cont levels=cont differences=neut lag5=cont lag10=neut
```
(SSF is Sub-Saharan Africa, which has only 5 years of GNI. The link 1 rows are omitted here.)

### 4. nls_incarceration-10-0: fails in 1996 (contradicted)
- **Gold:** "1985 onwards, white individuals have a significantly higher median wealth compared to
  black and Hispanic individuals."
- **Data:** true in 1985 and 1990. **In 1996, the white median ($8,850) is below the Hispanic median
  ($16,000).**
- **Possible cause (unverified):** 43% of white respondents have exactly $0 in 1996, against 23% in
  1990. That jump suggests missing values were coded as 0.
```
.venv/bin/python -c "import pandas as pd; d=pd.read_csv('$D/nls_incarceration/nls_incarceration_processed.csv'); print(d.groupby('race').composite_wealth_1996.agg(median='median', share_zero=lambda s: round((s==0).mean(),2)))"
```
```
          median  share_zero
race
black     4000.0        0.34
hipanic  16000.0        0.25
white     8850.0        0.43
```

### 5. introduction_pathways_non-native_plants-1-0: no positive relationship (unsupported)
- **Gold:** urban land use is positively related to the share of gardening-introduced plants
  (coefficient 0.22).
- **Data:** slightly negative and not significant (ρ = −0.11, p = 0.14, 191 plots).
- **Caveat:** the data has 9 urban measures and the gold doesn't say which it used. We used 2009 at
  500 m, chosen before running any analysis.
```
.venv/bin/python audit/run_audit.py audit/specs/introduction_pathways_non-native_plants-1-0.yaml --out /tmp/a
```
```
introduction_pathways_non-native_plants-1-0    unsupported
    urban_gardening          all                      unsupported  spearman=neut pearson=neut ols_controls=skip logs=skip trimmed=neut
```

### 6. meta_regression_raw-3-2: difference not distinguishable from chance (unsupported)
- **Gold:** original Psychology studies receive more citations than Experimental Economics ones
  (84 vs 80).
- **Data:** the direction matches (median 75 vs 67.5), but it isn't significant (p = 0.31; only 18
  Economics studies).
- **Numbers don't match:** the gold's Economics figure (80) matches the data's mean, but its Psychology
  figure (84) matches neither the mean (276) nor the median (75).
```
.venv/bin/python -c "import pandas as pd; d=pd.read_csv('$D/meta_regression_raw/meta-regression_study_data_heterogeneity_in_replication_projects.csv').drop_duplicates('title'); print(d.assign(field=d.discipline.map(lambda v: 'Economics' if v=='Economics' else 'Psychology')).groupby('field').citations.agg(['mean','median','count']).round(1))"
```
```
             mean  median  count
field
Economics    80.3    67.5     18
Psychology  276.1    75.0    117
```

## Passed
meta_regression-0-0, meta_regression_raw-4-0, meta_regression_raw-5-1, nls_incarceration-11-0.
nls_incarceration-11-0 holds on medians but not on means.

## Read with care
- "Failed" means **not supported by the provided data**. It does not mean the original study was
  wrong.
- For the World Bank tasks, the metadata says the data was rebuilt "based on the information provided
  in the paper", with different variables from the paper's.
- Case 2 and link 1 of case 3 were reclassified after review (Deviation 3 in the protocol). The raw
  script output in `results/audit/` still shows their original verdicts.
- This covers 10 tasks, and only golds that claim a direction.
