# Validity check: nls_incarceration-10-0 (median wealth of white vs black and Hispanic respondents, 1985-1996)
import pandas as pd, numpy as np
from scipy import stats
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_incarceration/"
d = pd.read_csv(D + "nls_incarceration_processed.csv")
print(d.race.value_counts())
for y in [1985, 1990, 1996]:
    c = f"composite_wealth_{y}"
    med = d.groupby("race")[c].median()
    w = d[d.race == "white"][c]
    tests = {r: stats.mannwhitneyu(w, d[d.race == r][c]).pvalue for r in med.index if r != "white"}
    print(y, "medians:", med.to_dict(), " Mann-Whitney p vs white:", {k: f"{v:.2g}" for k, v in tests.items()})
