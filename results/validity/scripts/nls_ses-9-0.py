# Validity check: nls_ses-9-0 -- strongest predictors of degree completion
# Gold: test scores and family size are strongest, coefficients -0.5229 and 0.0023 respectively
import pandas as pd
import statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_ses/"
d = pd.read_csv(D + "nls_ses_processed.csv")
d = d.rename(columns={"BA DEGREE COMPLETED": "ba", "SAMPLE_SEX": "sex", "SAMPLE_RACE": "race",
                      "ABILITY: COMPOSITE OF ASVAB SCORE": "asvab", "PERCENTILE IN CLASS": "pct", "FAMILY SIZE OF SAMPLE": "fam"})
d["ba"] = d.ba.astype(int)
f = "ba ~ asvab + pct + SES + fam + C(sex) + C(race)"
# Natural: logit with all predictors, raw units
m = smf.logit(f, d).fit(disp=0)
print("[natural logit raw]"); print(pd.DataFrame({"coef": m.params, "p": m.pvalues}).round(4))
# Alt 1: standardized continuous predictors to compare strength
z = d.copy()
for c in ["asvab", "pct", "SES", "fam"]:
    z[c] = (z[c] - z[c].mean()) / z[c].std()
m = smf.logit(f, z).fit(disp=0)
print("[alt1 logit standardized]"); print(pd.DataFrame({"coef": m.params, "p": m.pvalues}).round(4))
# Alt 2: linear probability model, raw units
m = smf.ols(f, d).fit()
print("[alt2 OLS raw]"); print(pd.DataFrame({"coef": m.params, "p": m.pvalues}).round(5))
