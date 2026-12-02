# Validity check: nls_ses-2-0 -- SES -> BA completion logit coefficient within each racial group
import pandas as pd
import statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_ses/"
s = pd.read_csv(D + "nls_ses_processed.csv")
s = s.rename(columns={"BA DEGREE COMPLETED": "ba", "SAMPLE_RACE": "race", "SAMPLE_SEX": "sex",
                      "ABILITY: COMPOSITE OF ASVAB SCORE": "ability", "PERCENTILE IN CLASS": "pct"})
s["ba"] = s["ba"].astype(int)
specs = [("Natural: ba ~ SES within race", "ba ~ SES"),
         ("Alt1: ba ~ SES + sex within race", "ba ~ SES + C(sex)")]
for label, f in specs:
    print(f"\n[{label}]")
    for r, g in s.groupby("race"):
        m = smf.logit(f, g).fit(disp=0)
        print(f"  {r:9s} n={len(g)} BA={g.ba.sum()}  SES coef={m.params['SES']:.4f}  p={m.pvalues['SES']:.4g}")
print("\n[Alt2: pooled interaction ba ~ SES * C(race)]")
m = smf.logit("ba ~ SES * C(race, Treatment('White'))", s).fit(disp=0)
print(m.summary2().tables[1][["Coef.", "P>|z|"]].round(4))
