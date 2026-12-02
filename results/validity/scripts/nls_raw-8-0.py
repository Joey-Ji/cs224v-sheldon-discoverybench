# Validity check: nls_raw-8-0 -- median family net wealth, white vs black and Hispanic, 1985/1990/1996
import pandas as pd
from scipy.stats import mannwhitneyu
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_raw/"
d = pd.read_csv(D + "nls_raw.csv")
race = d["Racial/ethnic cohort, 1979"].map({1: "black", 2: "hispanic", 3: "white(non-black non-hispanic)"})
cols = {"1985": "Family net wealth, 1985", "1990": "Family net wealth, 1990", "1996": "Family net wealth, 1996 (key data point)"}
print("Natural: median family net wealth by race per year, NaN dropped; Mann-Whitney white vs each group")
for y, c in cols.items():
    x = pd.DataFrame({"race": race, "w": d[c]}).dropna()
    med = x.groupby("race")["w"].agg(["median", "count"])
    w = x[x.race.str.startswith("white")].w
    pb = mannwhitneyu(w, x[x.race == "black"].w).pvalue
    ph = mannwhitneyu(w, x[x.race == "hispanic"].w).pvalue
    print(f"\n{y}:\n{med}\n white vs black p={pb:.2e}; white vs hispanic p={ph:.2e}")
