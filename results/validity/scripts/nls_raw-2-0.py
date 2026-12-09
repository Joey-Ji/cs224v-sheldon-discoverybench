# Validity check: nls_raw-2-0 (Black vs White BA completion, logit coefficient -0.9568)
import pandas as pd, numpy as np, statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_raw/"
d = pd.read_csv(D + "nls_raw.csv")
edu = [c for c in d.columns if "grade" in c.lower() or "degree" in c.lower() or "college" in c.lower()]
print("education-related columns:", edu)
print("No BA-degree / post-1979 attainment column exists; the only own-education variable is 'Highest grade completed, 1979'.")
# Natural proxy: BA = highest grade completed in 1979 >= 16, logit on black (Black vs non-Black non-Hispanic only)
d["race"] = d["Racial/ethnic cohort, 1979"]
x = d[d.race.isin([1, 3])].copy()
x["black"] = (x.race == 1).astype(int)
x["ba"] = (x["Highest grade completed, 1979"] >= 16).astype(int)
x = x[x["Highest grade completed, 1979"].notna()]
print("Age in 1979:", d["Age of respondent, 1979"].describe()[["min", "max"]].to_dict(), " share grade>=16:", round(x.ba.mean(), 4))
m = smf.logit("ba ~ black", x).fit(disp=0)
print("proxy logit coef black =", round(m.params.black, 4), "p =", round(m.pvalues.black, 4), "n =", len(x))
