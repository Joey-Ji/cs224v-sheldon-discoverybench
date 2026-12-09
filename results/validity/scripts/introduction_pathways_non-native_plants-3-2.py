# Validity check: introduction_pathways_non-native_plants-3-2 (urban x elevation interaction on proportion gardening-introduced)
import pandas as pd, numpy as np, statsmodels.api as sm, statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/introduction_pathways_non-native_plants/"
df = pd.read_csv(D + "invaded_niche_pathways.csv", sep="\t")
df.columns = [c.replace(".", "_") for c in df.columns]
d = df[df.n_total > 0].copy()
d["prop"] = d.n_gard / d.n_total
z = lambda s: (s - s.mean()) / s.std()
def fit(urb, label):
    d["u"] = z(d[urb]); d["e"] = z(d.elevation)
    m = smf.glm("prop ~ u * e", d, family=sm.families.Binomial(), var_weights=d.n_total).fit()
    print(f"== {label} ({urb}), n={len(d)}")
    print(m.summary().tables[1])
# Natural: binomial GLM, plot-scale current urban cover (2009, 50 m), standardized predictors
fit("urban_2009_50m", "natural")
# Alts: other buffers
fit("urban_2009_500m", "alt1")
fit("urban_2009_1000m", "alt2")
