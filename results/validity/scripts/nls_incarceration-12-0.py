# Validity check: nls_incarceration-12-0 (incarceration effect on wealth for black respondents across the wealth distribution)
import pandas as pd, numpy as np, statsmodels.formula.api as smf
import warnings; warnings.filterwarnings("ignore")
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_incarceration/"
d = pd.read_csv(D + "nls_incarceration_processed.csv")
b = d[d.race == "black"]
print("black n =", len(b), "ever_jailed =", b.ever_jailed.sum())
def qr(year, label):
    print("==", label, year)
    for q in [0.1, 0.25, 0.5, 0.75, 0.9]:
        m = smf.quantreg(f"composite_wealth_{year} ~ ever_jailed", b).fit(q=q)
        print(f"  q={q}: ever_jailed coef={m.params.ever_jailed:,.0f} p={m.pvalues.ever_jailed:.3f}  (intercept {m.params.Intercept:,.0f})")
# Natural: quantile regression on 1996 wealth (after the 1985-94 incarceration window)
qr(1996, "natural")
# Alt1: same on 1990 wealth
qr(1990, "alt1")
# Alt2: percentile-by-group comparison, 1996
for q in [0.1, 0.5, 0.9]:
    j = b[b.ever_jailed == 1].composite_wealth_1996.quantile(q); n = b[b.ever_jailed == 0].composite_wealth_1996.quantile(q)
    print(f"alt2 q={q}: jailed {j:,.0f} vs not {n:,.0f}")
