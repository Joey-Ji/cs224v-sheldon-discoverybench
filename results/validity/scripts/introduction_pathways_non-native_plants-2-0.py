# Validity check: introduction_pathways_non-native_plants-2-0 -- gardening-introduced plant prevalence by habitat
import pandas as pd
from scipy.stats import kruskal, mannwhitneyu
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/introduction_pathways_non-native_plants/"
d = pd.read_csv(D + "invaded_niche_pathways.csv", sep="\t")
print("Natural spec: n.gard per plot by habitat; Kruskal-Wallis across habitats; urban+cropland vs the rest")
g = d.groupby("habitat")["n.gard"].agg(["mean", lambda s: (s > 0).mean(), "count"])
g.columns = ["mean_n_gard", "frac_plots_with_gard", "n"]
print(g.sort_values("mean_n_gard").round(3))
print("Kruskal-Wallis across 10 habitats:", kruskal(*[x["n.gard"].values for _, x in d.groupby("habitat")]))
d["anthro"] = d.habitat.isin(["Urban", "Croplands"])
a, n = d[d.anthro]["n.gard"], d[~d.anthro]["n.gard"]
print(f"urban+cropland mean={a.mean():.3f} (n={len(a)}), natural mean={n.mean():.3f} (n={len(n)})")
print("Mann-Whitney:", mannwhitneyu(a, n))
print(f"frac plots with >=1 gardening sp: urban+crop={(a>0).mean():.3f}, natural={(n>0).mean():.3f}")
# Alt 1: gardening share of non-native species among invaded plots
inv = d[d["n.total"] > 0].copy()
inv["share"] = inv["n.gard"] / inv["n.total"]
print("\nAlt1 gardening share among invaded plots by habitat:\n", inv.groupby("habitat")["share"].agg(["mean", "count"]).round(3))
sa, sn = inv[inv.anthro]["share"], inv[~inv.anthro]["share"]
print(f"share urban+crop={sa.mean():.3f}, natural={sn.mean():.3f}", mannwhitneyu(sa, sn))
