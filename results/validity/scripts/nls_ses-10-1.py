# Validity check: nls_ses-10-1 (race and SES effects on BA completion, SES-only vs SES + academic characteristics)
import pandas as pd, numpy as np, statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_ses/"
d = pd.read_csv(D + "nls_ses_processed.csv")
d.columns = ["idx", "id", "race", "sex", "famsize", "ability", "ba", "pct", "ses"]
d["ba"] = d.ba.astype(int)
print(d[["ability", "pct", "ses"]].isna().sum().to_dict())
def show(label, m, keys):
    print(label, {k: (round(m.params[k], 4), round(m.pvalues[k], 4)) for k in keys}, "n =", int(m.nobs))
x = d[d.race.isin(["Black", "White"])].dropna(subset=["ses", "ability", "pct"]).copy()
x["black"] = (x.race == "Black").astype(int)
# Natural: Black+White, common complete-case sample, logit
m1 = smf.logit("ba ~ black + ses", x).fit(disp=0); m2 = smf.logit("ba ~ black + ses + ability + pct", x).fit(disp=0)
show("natural SES-only:", m1, ["black", "ses"]); show("natural +academic:", m2, ["black", "ses", "ability", "pct"])
# Alt1: all races, White reference, plus sex
a = d.dropna(subset=["ses", "ability", "pct"]).copy()
a1 = smf.logit("ba ~ C(race, Treatment('White')) + C(sex) + ses", a).fit(disp=0)
a2 = smf.logit("ba ~ C(race, Treatment('White')) + C(sex) + ses + ability + pct", a).fit(disp=0)
k = ["C(race, Treatment('White'))[T.Black]", "ses"]
show("alt1 SES-only:", a1, k); show("alt1 +academic:", a2, k)
# Alt2: linear probability model, natural sample
o1 = smf.ols("ba ~ black + ses", x).fit(); o2 = smf.ols("ba ~ black + ses + ability + pct", x).fit()
show("alt2 OLS SES-only:", o1, ["black", "ses"]); show("alt2 OLS +academic:", o2, ["black", "ses"])
