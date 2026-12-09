# Validity check: nls_incarceration-3-4 (and 3-3, same gold)
# Gold: at the 10th percentile of wealth, race, gender and incarceration do not significantly affect wealth,
# unlike at the 60th and 90th percentiles.
import pandas as pd
import statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_incarceration/"
d = pd.read_csv(D + "nls_incarceration_processed.csv")
print(d.race.value_counts().to_dict(), d.sex.value_counts().to_dict(), "jailed", int(d.ever_jailed.sum()))
def run(y, label):
    print(f"\n[{label}] {y} ~ race + sex + ever_jailed (ref: black, female)")
    print("  wealth quantiles:", d[y].quantile([.1, .6, .9]).round(0).to_dict())
    for q in (0.1, 0.6, 0.9):
        m = smf.quantreg(f"{y} ~ C(race) + C(sex) + ever_jailed", d).fit(q=q)
        print(f"  q={q}: " + "; ".join(f"{k}={m.params[k]:.0f} (p={m.pvalues[k]:.3g})" for k in m.params.index if k != "Intercept"))
# Natural: 1996 wealth (flagged 'key data point' in the raw NLS metadata)
run("composite_wealth_1996", "natural")
# Alt 1: 1990 wealth
run("composite_wealth_1990", "alt1")
