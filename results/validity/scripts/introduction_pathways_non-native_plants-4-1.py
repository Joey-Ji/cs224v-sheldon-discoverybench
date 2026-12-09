# Validity check: introduction_pathways_non-native_plants-4-1
# Gold: pathway x minimum residence time interaction; unintentional plants become more successful over time vs other pathways.
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import statsmodels.api as sm
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/introduction_pathways_non-native_plants/"
d = pd.read_csv(D + "invasion_success_pathways.csv")
d = d.rename(columns={"number.of.invaded.plots": "plots", "area.of.occupancy.10km": "aoo",
                      "habitat.range": "hab", "intro.pathway": "path"})
d["unint"] = (d.path == "Unintentional").astype(int)
print(d.path.value_counts().to_dict())

def fit(formula, fam, label):
    m = smf.glm(formula, d, family=fam).fit()
    print(f"\n[{label}] {formula}")
    print(m.summary2().tables[1][["Coef.", "P>|z|"]].round(4))
    return m

# Natural: count of invaded plots (success) ~ pathway * mrt, negative binomial GLM, Gardening as reference
fit("plots ~ C(path, Treatment('Gardening')) * mrt", sm.families.NegativeBinomial(), "natural NB plots")
# Per-pathway slope of log(plots) on mrt
for p, g in d.groupby("path"):
    s = smf.glm("plots ~ mrt", g, family=sm.families.NegativeBinomial()).fit()
    print(f"slope mrt in {p}: {s.params['mrt']:.4f} (p={s.pvalues['mrt']:.3f}, n={len(g)})")
# Alt 1: Unintentional vs all others
fit("plots ~ unint * mrt", sm.families.NegativeBinomial(), "alt1 unint-vs-rest NB plots")
# Alt 2: area of occupancy as the success measure
fit("aoo ~ C(path, Treatment('Gardening')) * mrt", sm.families.Poisson(), "alt2 Poisson AOO")
