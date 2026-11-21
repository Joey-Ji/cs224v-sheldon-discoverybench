# Stage 1: well-posedness checklist

The checks are defined in [PROTOCOL.md](PROTOCOL.md#stage-1-well-posedness-checklist). This stage used
only the query, the gold, the task metadata and the data's columns. No statistics were run and no
agent answers were used. Each entry lists its evidence and needs a team member's verification.

## Summary

Key: ✓ = pass, ✗ = fail.

| Task | C1 exist | C2 mapping | C3 testable | C4 coverage | C5 consistent | F1 model numbers | F2 causal | Verdict |
|---|---|---|---|---|---|---|---|---|
| worldbank_education_gdp-1-0 | ✓ | ✗ | ✓ | ✗ | ✓ | | ● | underspecified |
| worldbank_education_gdp_indicators-3-0 | ✓ | ✗ | ✓ | ✗ | ✓ | | ● | underspecified |
| worldbank_education_gdp-4-0 | ✗ | – | ✓ | – | ✓ | | ● | **ill-posed** |
| introduction_pathways_non-native_plants-1-0 | ✓ | ✗ | ✓ | ✓ | ✓ | ● | | underspecified |
| meta_regression-0-0 | ✓ | ✓ | ✓ | ✓ | ✓ | | | well-posed |
| meta_regression_raw-4-0 | ✓ | ✓ | ✓ | ✓ | ✓ | | | well-posed |
| meta_regression_raw-3-2 | ✓ | ✓ | ✓ | ✓ | ✓ | | | well-posed |
| meta_regression_raw-5-1 | ✓ | ✓ | ✓ | ✓ | ✓ | | | well-posed |
| nls_incarceration-10-0 | ✓ | ✓ | ✓ | ✓ | ✓ | | | well-posed |
| nls_incarceration-11-0 | ✓ | ✓ | ✓ | ✓ | ✓ | | | well-posed |

**Result:** 6 well-posed, 3 underspecified, 1 ill-posed. All three World Bank golds fail at least one
check. Per the protocol, `worldbank_education_gdp-4-0` is not tested in Stage 2. The underspecified
golds are tested, with the caveats below.

## Evidence

### worldbank_education_gdp-1-0: underspecified
**Gold:** "positive relationship between education expenditure and per capita GDP across developing
countries, implying that increases in education spending lead to higher economic output per capita."
- **C1 ✓:** education expenditure exists as `NY.ADJ.AEDU.GN.ZS` (% of GNI). The output variable is
  covered under C2.
- **C2 ✗:**
  - there is no GDP series; the closest is GNI per capita (`NY.GNP.PCAP.KD`);
  - spending is available only as a share of GNI, not as an amount, while the gold speaks of
    "increases in education spending".
- **C4 ✗:** "developing countries" means the two groups in the data. For Sub-Saharan Africa (`SSF`),
  GNI per capita covers 2011–2015 only (5 rows < 10). Lower Middle Income (`LMC`) has 1975–2015.
- **F2:** "lead to".

### worldbank_education_gdp_indicators-3-0: underspecified
**Gold:** "education expenditure significantly enhances human capital, as proxied by increases in the
labor force, which in turn contributes to an increase in per capita GDP."
- **C2 ✗:**
  - "increases in the labor force" is the size of the labour force, but the only labour series is the
    participation rate (% of population 15+);
  - GDP is again only available as GNI per capita.
- **C4 ✗:** for link 2 (labour force → GDP), SSF GNI covers 5 years. Labour force participation covers
  1991–2015 (25 rows) for both groups.
- **F2:** "enhances", "contributes to".

### worldbank_education_gdp-4-0: ill-posed
**Gold:** "As labor productivity increases, it positively impacts the economic output, as evidenced by
an increase in the annual percentage growth of exports."
- **C1 ✗:** there is no labour-productivity series. The dataset has education expenditure, export
  growth, GNI per capita, primary and secondary enrollment, and labour force participation. The query
  also asks about "labor productivity".
- **F2:** "positively impacts".

### introduction_pathways_non-native_plants-1-0: underspecified
**Gold:** "relationship between the degree of urban land use and the proportion of gardening-introduced
non-native plants. The relation is positive with a coefficient of 0.22."
- **C2 ✗:** "degree of urban land use" matches 9 columns, `urban.{1956,1993,2009}.{50,500,1000}m`, and
  the gold doesn't say which. The proportion is derivable as `n.gard / n.total`.
- **C4 ✓:** 632 plots, of which 191 have at least one non-native plant.
- **F1:** "coefficient of 0.22" comes from an unstated model.

### meta_regression-0-0: well-posed
**Gold:** effect sizes are larger in original than replication studies, in both Experimental Economics
and Psychology, "on the Fisher-z scale".
- **C1/C2 ✓:** `fiso` and `fisr` are the original and replication effect sizes on the Fisher-z scale,
  as the gold specifies. The domain is `project.x`.
- **C4 ✓:** Psychology has 68 rows and Experimental Economics 18.
- The stated means (0.57 vs 0.31, 0.5 vs 0.24) are plain averages, not model output, so F1 doesn't
  apply.

### meta_regression_raw-4-0: well-posed
**Gold:** in Experimental Economics, replications have slightly more authors than originals (2.7 vs 3.3).
- **C1/C2 ✓:** `n_authors.o` and `n_authors.r`; Experimental Economics is `discipline == 'Economics'`.
- **C4 ✓:** 18 Economics studies.

### meta_regression_raw-3-2: well-posed
**Gold:** original Psychology studies receive more citations than Experimental Economics ones (80 vs 84).
- **C1/C2 ✓:** `citations` (of the original study); Psychology is `discipline` ∈ {Social, Cognitive}.
- **C4 ✓:** 117 Psychology and 18 Economics original studies, each counted once by title.
- **Note:**
  - the query asks only for the Economics average, while the gold adds the comparison. This is
    consistent, not a C5 failure;
  - many rows repeat the same original study once per lab, so a study should be counted once (see
    the spec).

### meta_regression_raw-5-1: well-posed
**Gold:** authors of original Psychology studies have higher citation metrics than replication authors.
It gives averages (3000 vs 430) and maxima (6300 vs 970).
- **C1/C2 ✓:** `author_citations_avg.o/.r` and `author_citations_max.o/.r`. "Citation metrics" is
  defined by the gold as the average and the maximum, and both exist.
- **C4 ✓:** 117 original Psychology studies and 909 Psychology replications.
- **Note:** the spec tests the averages only.

### nls_incarceration-10-0: well-posed
**Gold:** "1985 onwards, white individuals have a significantly higher median wealth compared to black
and Hispanic individuals."
- **C1/C2 ✓:** `composite_wealth_1985`, `_1990` and `_1996` cover "1985 onwards"; `race` has the values
  white, black and `hipanic` (spelled that way in the data).
- **C4 ✓:** 7,099 white, 3,013 Black and 1,901 Hispanic respondents.

### nls_incarceration-11-0: well-posed
**Gold:** "Gender disparities exist in median wealth in 1985 among individuals who were ever
incarcerated, with males having higher median wealth than females."
- **C1/C2 ✓:** `composite_wealth_1985`, `sex`, and `ever_jailed`, which is defined as "jailed between
  1985 to 1994".
- **C4 ✓:** 289 ever-jailed respondents: 252 male and 37 female.
- **Note:** "ever incarcerated" is measured over 1985–1994, so much of the incarceration may come after
  the 1985 wealth measure. That affects interpretation, not testability.
