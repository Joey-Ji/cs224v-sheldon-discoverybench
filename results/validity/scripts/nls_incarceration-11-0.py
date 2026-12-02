# Validity check: nls_incarceration-11-0 -- median 1985 wealth disparities among ever-incarcerated
import pandas as pd
from scipy.stats import mannwhitneyu, kruskal
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_incarceration/"
d = pd.read_csv(D + "nls_incarceration_processed.csv")
j = d[d.ever_jailed == 1]
print("ever_jailed n =", len(j), j.sex.value_counts().to_dict())
print("Natural: median composite_wealth_1985 among ever_jailed by sex, race, race x sex")
print(j.groupby("sex")["composite_wealth_1985"].agg(["median", "mean", "count"]))
m, f = j[j.sex == "male"]["composite_wealth_1985"], j[j.sex == "female"]["composite_wealth_1985"]
print("Mann-Whitney male vs female:", mannwhitneyu(m, f))
print(j.groupby("race")["composite_wealth_1985"].agg(["median", "mean", "count"]))
print("Kruskal by race:", kruskal(*[x.values for _, x in j.groupby("race")["composite_wealth_1985"]]))
print(j.groupby(["race", "sex"])["composite_wealth_1985"].agg(["median", "count"]))
