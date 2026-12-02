# Validity check: nls_ses-3-0 -- does SES -> BA completion vary by sex?
# Gold: SES effect significant (p<0.001) in both sexes; slightly stronger for females (0.4995) than males (0.4467)
import pandas as pd
import statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_ses/"
d = pd.read_csv(D + "nls_ses_processed.csv")
d = d.rename(columns={"BA DEGREE COMPLETED": "ba", "SAMPLE_SEX": "sex", "SAMPLE_RACE": "race",
                      "ABILITY: COMPOSITE OF ASVAB SCORE": "asvab", "PERCENTILE IN CLASS": "pct", "FAMILY SIZE OF SAMPLE": "fam"})
d["ba"] = d.ba.astype(int)
# Natural: logit BA ~ SES, separately by sex
for s, g in d.groupby("sex"):
    m = smf.logit("ba ~ SES", g).fit(disp=0)
    print(f"[natural] {s}: SES coef {m.params['SES']:.4f} p={m.pvalues['SES']:.2g} n={len(g)}")
# Alt 1: add race control
for s, g in d.groupby("sex"):
    m = smf.logit("ba ~ SES + C(race)", g).fit(disp=0)
    print(f"[alt1 +race] {s}: SES coef {m.params['SES']:.4f} p={m.pvalues['SES']:.2g}")
# Alt 2: pooled with SES x sex interaction
m = smf.logit("ba ~ SES * C(sex)", d).fit(disp=0)
print("[alt2 interaction]", m.params.round(4).to_dict(), "p_int", round(m.pvalues.iloc[-1], 3))
