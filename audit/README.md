# DiscoveryBench gold audit: summary

We checked whether 10 DiscoveryBench gold hypotheses are supported by the data the agent is given.

**Finding: 5 of 10 golds can't be reached from the provided data, and in each case the cause is how
the data was prepared, not a gold that is wrong about the source study.** An agent that analyses the
provided data faithfully is marked wrong on these tasks.

| Task | Result | Cause |
|---|---|---|
| worldbank_education_gdp-4-0 | untestable | the gold's variable was never shipped |
| worldbank_education_gdp-1-0 | untestable | spending shipped as % of GNI, not the paper's measure |
| worldbank_education_gdp_indicators-3-0 | contradicted on the shipped variables | participation rate shipped in place of total labour force |
| nls_incarceration-10-0 | contradicted in 1996 | missing wealth values coded as $0 |
| introduction_pathways_non-native_plants-1-0 | unsupported | depends on an unstated definition or model |
| meta_regression_raw-3-2 | passes, weakly | numbers reproduce; the difference is trivial |
| meta_regression-0-0, meta_regression_raw-4-0, meta_regression_raw-5-1, nls_incarceration-11-0 | pass | |

The method is in [PROTOCOL.md](PROTOCOL.md) and the full results are in [REPORT.md](REPORT.md). The
original verdicts came from a script with rules fixed in advance. Two later reviews changed how
some are read; these are recorded as Deviations 3 and 4 in the protocol.

## Reproduce
```
git submodule update --init discoverybench
python3.12 -m venv .venv && .venv/bin/pip install pandas numpy scipy statsmodels pyyaml pytest
.venv/bin/python -m pytest -q audit/tests                                       # script checks
.venv/bin/python audit/run_audit.py audit/specs/*.yaml --out results/audit      # pre-registered audit
.venv/bin/python audit/metric_check.py                                          # cases 2 and 3
.venv/bin/python audit/followup_checks.py                                       # cases 4, 5 and 6
```
In `run_audit.py` output, `supp`/`cont`/`neut` mean an analysis supports the gold, contradicts it, or
found nothing significant. The first analysis listed decides the verdict.

## The five failures

### 1. worldbank_education_gdp-4-0: the gold's variable isn't in the data
- **Gold:** "As labor productivity increases, it positively impacts … growth of exports."
- **What's wrong:** there is no labour-productivity series. The data has these 6 series:
```
.venv/bin/python -c "import pandas as pd; print(pd.read_csv('discoverybench/discoverybench/real/test/worldbank_education_gdp/worldbank_education_gdp.csv')['Series Name'].dropna().unique().tolist())"
```
```
['GNI per capita (constant 2015 USdollar)', 'Adjusted savings: education expenditure (percentage of GNI)',
 'Exports of goods and services (annual percentage growth)', 'School enrollment, primary (percentage gross)',
 'School enrollment, secondary (percentage gross)',
 'Labor force participation rate, total (percentage of total population ages 15+) (modeled ILO estimate)']
```
(Output wrapped across lines.)

### 2. worldbank_education_gdp-1-0: the answer depends on how spending is measured
- **Gold:** education expenditure has a positive relationship with per capita GDP.
- **What's wrong:** the result flips with the spending measure, and both available measures have GNI
  built in.
  - **% of GNI** (the shipped measure) divides by GNI, which pushes the result negative.
  - **$ per person** multiplies by GNI, which pushes it positive. Shuffling the yearly spending shares
    still gives a 0.97 correlation, so that correlation is built in.
  - The metadata says the paper used % of government expenditure, which isn't in the data.
- Output of `audit/metric_check.py` (first block):
```
worldbank_education_gdp-1-0: spending -> gni_pc, LMC, 1975-2015
  % of GNI      trend cont (p=4e-05)  levels cont (p=0.001)  differences neut (p=0.6)  lag5 cont (p=0.009)  lag10 neut (p=0.7)
  $ per person  trend supp (p=1e-09)  levels supp (p=2e-25)  differences supp (p=0.002)  lag5 supp (p=2e-06)  lag10 supp (p=0.0002)
  levels r($ per person, gni_pc) = 0.97; with shares shuffled: 95% range 0.95 to 0.98
```

### 3. worldbank_education_gdp_indicators-3-0: a rate was shipped in place of a total
- **Gold:** spending → larger labour force → higher per capita GDP.
- **Link 2 (labour force → GNI per capita):** on the shipped data it runs backwards. The participation
  *rate* falls from 57.1% to 55.5% between 1991 and 2015 while GNI per capita doubles.
- **Why that isn't a fair test:** the gold says "labor force" and the metadata says the paper used
  *total* labour force. The total very likely rose with population, but neither it nor population is
  in the data, so the gold's version can't be checked.
- **Link 1 (spending → labour force):** flips with the spending measure, as in case 2.
```
.venv/bin/python audit/run_audit.py audit/specs/worldbank_education_gdp_indicators-3-0.yaml --out /tmp/a
```
```
    link2_labour_gdp         SSF                      untestable   trend=skip levels=skip differences=skip lag5=skip lag10=skip
    link2_labour_gdp         LMC                      contradicted trend=cont levels=cont differences=neut lag5=cont lag10=neut
```
(SSF is Sub-Saharan Africa, which has only 5 years of GNI. The link 1 rows are omitted here.)

### 4. nls_incarceration-10-0: missing values were coded as $0
- **Gold:** "1985 onwards, white individuals have a significantly higher median wealth compared to
  black and Hispanic individuals."
- **Provided (processed) data:** true in 1985 and 1990, but in 1996 the white median ($8,850) is below
  the Hispanic median ($16,000).
- **Cause:** the benchmark's raw NLS file, shipped with a sibling task, has no 1996 wealth value for
  53% of white respondents. In the processed file, 43% of white respondents have exactly $0. On the
  raw file's non-missing values the gold holds: white $42,600 vs Hispanic $9,800.
- **Caveat:** the two files measure wealth differently (net wealth vs a sum of five asset variables),
  so their medians aren't directly comparable. The missing-value pattern is what matters.
- Output of `audit/followup_checks.py` (block 2):
```
          raw: share missing  raw: median (non-missing)  processed: share == 0  processed: median
black                   0.33                     2562.5                   0.34             4000.0
hispanic                0.32                     9800.0                   0.25            16000.0
white                   0.53                    42600.0                   0.43             8850.0
```

### 5. introduction_pathways_non-native_plants-1-0: holds for counts, not for the proportion
- **Gold:** urban land use is positively related to the *proportion* of gardening-introduced plants
  (coefficient 0.22).
- **Data:** with the proportion among plots that have any non-native plants, no urban measure gives a
  significant positive relationship. With the *count* of gardening plants across all plots, all 9
  measures are strongly positive.
- **What's wrong:** the gold doesn't say which urban measure, which definition or which model the
  0.22 comes from, and the result depends on it.
- Output of `audit/followup_checks.py` (block 3, 3 of the 9 rows; the other 6 show the same pattern):
```
   measure            proportion, non-empty plots (n=191)   count, all plots (n=632)
   urban.2009.50m     rho=-0.06 p=0.45                     rho=+0.32 p=6e-17
   urban.2009.500m    rho=-0.11 p=0.14                     rho=+0.40 p=5e-25
   urban.2009.1000m   rho=-0.13 p=0.08                     rho=+0.38 p=1e-22
```

## A weak pass: meta_regression_raw-3-2
- **Gold:** original Psychology studies receive more citations than Experimental Economics ones
  (84 vs 80).
- **Data:** the gold's numbers reproduce if "Psychology" means the RPP project only. The 4-citation gap
  is far from significant (p = 0.91), but the gold says "tend to", not "significantly".
- The pre-registered script rated this "unsupported" because its spec counted all Psychology projects.
- Output of `audit/followup_checks.py` (block 1):
```
   Economics (project ee)                     80.3  n=18
   Psychology, RPP project only               84.4  n=97
   Psychology, all projects, one per study   276.1  n=117
   RPP vs Economics: Mann-Whitney p=0.91
```

## Read with care
- **The golds may be correct about their source studies.** The audit shows a mismatch between the
  golds and the data given to agents.
- **The 10 tasks come from only 5 datasets,** and results cluster by dataset: all 3 World Bank tasks
  fail and all 4 meta-regression tasks pass. Treat this as 5 datasets examined, not 10 independent
  samples.
- **Only golds that claim a direction were audited.**
- **The follow-up checks were done after seeing the results,** so they explain verdicts but weren't
  fixed in advance. The raw script output in `results/audit/` still shows the original verdicts.
- **Time-series p-values are optimistic,** because the regressions don't correct for autocorrelation.

## Follow-up: golds that contradict each other (nls_incarceration)
Done after the 10-task audit, so not part of the pre-registered protocol.

**Process**
1. `audit/anomaly_scan.py` scans every test CSV with fixed thresholds (no LLM) and lists candidate
   anomalies: value spikes, coded missing values, uneven coverage, duplicated columns and rows.
2. Flags were read by hand. The one followed up is the jump in $0 wealth values among white
   respondents in 1996 (23% to 43%).
3. `audit/nls_gold_check.py` recomputes four golds on the provided file with the $0 values kept and
   with them dropped. Each check states in a comment what result would make its claim false, and gold
   numbers are read from the benchmark's answer key.

**Result: no single treatment of the $0 values satisfies all four golds.**

| Task | Gold | $0 kept | $0 dropped |
|---|---|---|---|
| nls_incarceration-13-0 | Black women's Gini: 0.937317, 0.857276, 0.809152 | exact match | 0.863105, 0.78349, 0.711117 |
| nls_incarceration-14-0 | Black females' median rose 1385.71%, 1985 to 1990 | exact match | +111.38% |
| nls_incarceration-15-0 | White inequality rose 1990 to 1996 (0.775593 to 0.781602) | exact match | falls (0.714196 to 0.616227) |
| nls_incarceration-10-0 | White median highest from 1985 on | false in 1996 ($8,850 vs $16,000) | true ($126,000 vs $58,100) |

**Cause.** In the raw NLS file, two sample groups (9 and 12; 1,643 respondents, all in the same racial
cohort) have no 1996 wealth value at all. This matches NLSY79's supplemental sample of economically
disadvantaged white respondents, which was dropped after 1990. The processed file has no respondent
ID, so individual $0 rows can't be matched to them; the evidence is that the counts line up.

**Independent report.** DataSTORM (arXiv 2604.06474, Appendix D, pp. 18-19) on DiscoveryBench's train
split: "Upon manual inspection of 10 cases, we were unable to verify the computations underlying the
gold labels, and observed that many appear to contain erroneous annotations."

**Code and results**

| File | What it is |
|---|---|
| `audit/anomaly_scan.py` | the scan |
| `results/audit/anomaly_flags.csv` | all 499 flags |
| `results/audit/anomaly_scan.txt` | flag counts per dataset and check |
| `audit/nls_gold_check.py` | the gold recomputation, the raw-file sample check and the DataSTORM quote check |
| `results/audit/nls_gold_check.txt` | its full output |

```
.venv/bin/python audit/anomaly_scan.py discoverybench/discoverybench/real/test results/audit/anomaly_flags.csv
.venv/bin/python audit/nls_gold_check.py
```
The quote check needs the paper's text (not stored here): download `arxiv.org/pdf/2604.06474`
(sha256 `4744e647…74ee70`), extract it with `pypdf`, and pass the file as `--datastorm-text`.

**Limits**
- Most scan flags are harmless (real zeros, interpolated columns). Deciding which matter was manual.
- Only three treatments of the data were tried.
- In `requirements_engineering_for_ML_enabled_systems`, 82 of 276 rows hold the code -77 in the
  questions the golds use, and some gold percentages match none of five denominators tried. This was
  not followed up.
