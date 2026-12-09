# Validity check: nls_ses-8-1 (Black vs White BA completion, factor -0.9568)
import pandas as pd, numpy as np, statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_ses/"
d = pd.read_csv(D + "nls_ses_processed.csv")
d.columns = ["idx", "id", "race", "sex", "famsize", "ability", "ba", "pct", "ses"]
print(d.race.value_counts(), d.ba.value_counts())
x = d[d.race.isin(["Black", "White"])].copy()
x["black"] = (x.race == "Black").astype(int); x["ba"] = x.ba.astype(int)
m = smf.logit("ba ~ black", x).fit(disp=0)
print("Natural logit ba ~ black (Black+White): coef =", round(m.params.black, 4), "p =", m.pvalues.black, "n =", len(x))
# Alt1: all races with Black and Hispanic dummies (White reference)
a = d.copy(); a["ba"] = a.ba.astype(int)
m1 = smf.logit("ba ~ C(race, Treatment('White'))", a).fit(disp=0)
print("Alt1 logit with Hispanic too:", m1.params.round(4).to_dict())
# Alt2: control for sex
m2 = smf.logit("ba ~ black + C(sex)", x).fit(disp=0)
print("Alt2 + sex:", m2.params.round(4).to_dict())
