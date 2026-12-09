# Validity check: nls_ses-10-2 -- SES (and race) logit coefficients on BA completion before/after adding academic characteristics
import pandas as pd
import statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_ses/"
s = pd.read_csv(D + "nls_ses_processed.csv")
s = s.rename(columns={"BA DEGREE COMPLETED": "ba", "SAMPLE_RACE": "race", "SAMPLE_SEX": "sex",
                      "ABILITY: COMPOSITE OF ASVAB SCORE": "ability", "PERCENTILE IN CLASS": "pct"})
s["ba"] = s["ba"].astype(int)
print("BA rate:", s.ba.mean().round(4), "n =", len(s))

def fit(f, label, data=s):
    m = smf.logit(f, data).fit(disp=0)
    keep = [k for k in m.params.index if k != "Intercept"]
    print(f"\n[{label}] {f}")
    for k in keep:
        print(f"  {k:35s} coef={m.params[k]: .4f}  p={m.pvalues[k]:.4f}")

print("\nNatural spec: logit, race dummies with White as reference")
fit("ba ~ SES", "M1 SES only")
fit("ba ~ SES + C(race, Treatment('White'))", "M2 SES + race")
fit("ba ~ SES + C(race, Treatment('White')) + ability + pct", "M3 SES + race + academics")
# Alt 1: single race indicator White vs non-White (gold reports one race coefficient)
s["white"] = (s.race == "White").astype(int)
fit("ba ~ SES + white", "Alt1 M2 white dummy", s)
fit("ba ~ SES + white + ability + pct", "Alt1 M3 white dummy", s)
# Alt 2: add sex as control
fit("ba ~ SES + C(race, Treatment('White')) + C(sex)", "Alt2 M2 + sex")
fit("ba ~ SES + C(race, Treatment('White')) + C(sex) + ability + pct", "Alt2 M3 + sex")
# Alt 3: race label-encoded as one numeric code (alphabetical: Black=0, Hispanic=1, White=2), since gold reports a single race coefficient
s["race_code"] = s.race.astype("category").cat.codes
fit("ba ~ SES + race_code", "Alt3 M2 race label-encoded", s)
fit("ba ~ SES + race_code + ability + pct", "Alt3 M3 race label-encoded", s)
