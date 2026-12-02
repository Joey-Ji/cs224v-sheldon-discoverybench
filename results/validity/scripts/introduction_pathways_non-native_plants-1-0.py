# Validity check: introduction_pathways_non-native_plants-1-0 (urban land use vs proportion gardening-introduced, coef 0.22)
import pandas as pd, numpy as np, statsmodels.api as sm, statsmodels.formula.api as smf
from scipy import stats
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/introduction_pathways_non-native_plants/"
df = pd.read_csv(D + "invaded_niche_pathways.csv", sep="\t")
df.columns = [c.replace(".", "_") for c in df.columns]
d = df[df.n_total > 0].copy()
d["prop"] = d.n_gard / d.n_total
d["u"] = (d.urban_2009_50m - d.urban_2009_50m.mean()) / d.urban_2009_50m.std()
# Natural: binomial GLM of proportion gardening on standardized urban cover (2009, 50 m)
m = smf.glm("prop ~ u", d, family=sm.families.Binomial(), var_weights=d.n_total).fit()
print("natural binomial GLM: coef u =", round(m.params.u, 3), "p =", round(m.pvalues.u, 3), "n =", len(d))
# Alt1: Pearson correlation of proportion with urban cover, each buffer
for c in [c for c in d.columns if c.startswith("urban_")]:
    r, p = stats.pearsonr(d[c], d.prop)
    print(f"alt1 corr prop~{c}: r={r:.3f} p={p:.3f}")
# Alt2: OLS of proportion on raw urban 2009 50m
o = smf.ols("prop ~ urban_2009_50m", d).fit()
print("alt2 OLS raw slope =", round(o.params.urban_2009_50m, 3), "p =", round(o.pvalues.urban_2009_50m, 3))
# Alt3: count of gardening-introduced species (all 632 plots), Poisson GLM on standardized urban 2009 50m
a = df.copy(); a["u"] = (a.urban_2009_50m - a.urban_2009_50m.mean()) / a.urban_2009_50m.std()
pm = smf.glm("n_gard ~ u", a, family=sm.families.Poisson()).fit()
print("alt3 Poisson count n_gard: coef u =", round(pm.params.u, 3), "p =", round(pm.pvalues.u, 4))
