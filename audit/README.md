# DiscoveryBench gold audit: what failed

We checked whether 10 DiscoveryBench gold hypotheses are supported by the data the agent is given.
**6 of 10 are not.** The method is in [PROTOCOL.md](PROTOCOL.md) and the full results are in
[REPORT.md](REPORT.md).

## Reproduce
```
git submodule update --init discoverybench
python3.12 -m venv .venv && .venv/bin/pip install pandas numpy scipy statsmodels pyyaml pytest
.venv/bin/python -m pytest -q audit/tests                                       # script checks
.venv/bin/python audit/run_audit.py audit/specs/*.yaml --out results/audit      # full audit
```
Each case below also has a short check you can run on its own. Set the data path first:
`D=discoverybench/discoverybench/real/test`.

## Failures

### 1. worldbank_education_gdp-4-0: the gold's variable isn't in the data
- **Gold:** "As labor productivity increases, it positively impacts … growth of exports."
- **What's wrong:** there is no labour-productivity series in the data.
- **Check:** this lists the 6 series the data has; none is labour productivity.
  ```
  .venv/bin/python -c "import pandas as pd; print(pd.read_csv('$D/worldbank_education_gdp/worldbank_education_gdp.csv')['Series Name'].dropna().unique())"
  ```

### 2. worldbank_education_gdp-1-0: wrong direction
- **Gold:** education expenditure has a positive relationship with per capita GDP.
- **Data:** in Lower Middle Income countries, spending (% of GNI) is *negatively* related to GNI per
  capita (β = −333 after controlling for year, p < 10⁻⁴). Sub-Saharan Africa has only 5 years of GNI,
  too few to test. The data has GNI, not GDP.
- **Check:** `.venv/bin/python audit/run_audit.py audit/specs/worldbank_education_gdp-1-0.yaml --out /tmp/a`

### 3. worldbank_education_gdp_indicators-3-0: the second link runs backwards
- **Gold:** spending → larger labour force → higher per capita GDP.
- **Data, link 1 (spending → labour force participation):** holds in Lower Middle Income countries
  (β = 3.63, p < 10⁻⁵), but not in Sub-Saharan Africa (p = 0.57).
- **Data, link 2 (labour force participation → GNI per capita):** reversed. Participation *falls*
  from 57.1% to 55.5% between 1991 and 2015 while GNI per capita doubles (β = −115, p < 10⁻⁶).
- **Check:** `.venv/bin/python audit/run_audit.py audit/specs/worldbank_education_gdp_indicators-3-0.yaml --out /tmp/a`

### 4. nls_incarceration-10-0: fails in 1996
- **Gold:** "1985 onwards, white individuals have a significantly higher median wealth compared to
  black and Hispanic individuals."
- **Data:** true in 1985 and 1990. **In 1996, the white median ($8,850) is below the Hispanic median
  ($16,000).**
- **Possible cause (unverified):** 43% of white respondents have exactly $0 in 1996, against 23% in
  1990. That jump suggests missing values were coded as 0.
- **Check:**
  ```
  .venv/bin/python -c "import pandas as pd; d=pd.read_csv('$D/nls_incarceration/nls_incarceration_processed.csv'); print(d.groupby('race').composite_wealth_1996.agg(['median', lambda s: (s==0).mean()]))"
  ```

### 5. introduction_pathways_non-native_plants-1-0: no positive relationship
- **Gold:** urban land use is positively related to the share of gardening-introduced plants
  (coefficient 0.22).
- **Data:** slightly negative and not significant (ρ = −0.11, p = 0.14, 191 plots).
- **Caveat:** the data has 9 urban measures and the gold doesn't say which it used. We used 2009 at
  500 m, chosen before running any analysis.
- **Check:** `.venv/bin/python audit/run_audit.py audit/specs/introduction_pathways_non-native_plants-1-0.yaml --out /tmp/a`

### 6. meta_regression_raw-3-2: difference not distinguishable from chance
- **Gold:** original Psychology studies receive more citations than Experimental Economics ones
  (84 vs 80).
- **Data:** the direction matches (median 75 vs 67.5), but it isn't significant (p = 0.31; only 18
  Economics studies).
- **Numbers don't match:** the gold's Economics figure (80) matches the data's mean exactly, but its
  Psychology figure (84) matches neither the mean (276) nor the median (75).
- **Check:**
  ```
  .venv/bin/python -c "import pandas as pd; d=pd.read_csv('$D/meta_regression_raw/meta-regression_study_data_heterogeneity_in_replication_projects.csv').drop_duplicates('title'); print(d.groupby(d.discipline=='Economics').citations.agg(['mean','median','count']))"
  ```

## Passed
meta_regression-0-0, meta_regression_raw-4-0, meta_regression_raw-5-1, nls_incarceration-11-0.
nls_incarceration-11-0 holds on medians but not on means.

## Read with care
- "Failed" means **not supported by the provided data**. It does not mean the original study was
  wrong.
- For the World Bank tasks, the metadata says the data was rebuilt "based on the information provided
  in the paper", with different variables from the paper's.
- This covers 10 tasks, and only golds that claim a direction.
