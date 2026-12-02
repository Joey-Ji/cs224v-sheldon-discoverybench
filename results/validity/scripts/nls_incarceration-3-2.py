# Validity check: nls_incarceration-3-2 (percentile at which race, sex, incarceration are insignificant for wealth)
import pandas as pd, numpy as np, statsmodels.formula.api as smf
import warnings; warnings.filterwarnings("ignore")
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_incarceration/"
d = pd.read_csv(D + "nls_incarceration_processed.csv")
def run(year, label):
    print("==", label, year)
    for q in [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]:
        m = smf.quantreg(f"composite_wealth_{year} ~ C(race, Treatment('white')) + C(sex) + ever_jailed", d).fit(q=q)
        ps = m.pvalues.drop("Intercept")
        print(f"  q={q}: " + "  ".join(f"{k.split('[')[-1].rstrip(']')}:{m.params[k]:,.0f}(p={ps[k]:.3f})" for k in ps.index))
# Natural: quantile regression on 1996 wealth, deciles
run(1996, "natural")
# Alt1: 1985 wealth
run(1985, "alt1")
