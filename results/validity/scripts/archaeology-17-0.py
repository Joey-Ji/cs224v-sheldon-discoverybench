# Validity check: archaeology-17-0 (PCA on forms of capital, 100-year slices; LN 2200-1700 BCE)
import pandas as pd, numpy as np
from sklearn.decomposition import PCA
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/archaeology/"
df = pd.read_csv(D + "capital.csv", decimal=",")
X = df.drop(columns=["BCE", "group", "color"]).astype(float)
def run(Xm, label):
    pca = PCA(n_components=2).fit(Xm)
    sc = pca.transform(Xm)
    out = pd.DataFrame({"BCE": df.BCE, "group": df.group, "PC1": sc[:, 0], "PC2": sc[:, 1]})
    print("==", label, "explained var", pca.explained_variance_ratio_.round(3))
    print(out.to_string(index=False))
    g = out.groupby("group", sort=False)[["PC1", "PC2"]].agg(["mean", lambda s: (s > 0).mean()])
    print(g.round(2))
    ln = out[out.group == "LN"]
    print("LN rows with PC2>0:", (ln.PC2 > 0).sum(), "/", len(ln), "; LN PC1<0:", (ln.PC1 < 0).sum())
    print("Groups other than LN with mean PC2>1:", g[g[("PC2", "mean")] > 1].index.tolist())
    print("1700 BCE:", out[out.BCE == 1700][["PC1", "PC2"]].values)
# Natural: PCA on given Z values (already standardized), sklearn default sign convention
run(X, "natural: PCA on Z values")
# Alt 1: re-standardize columns
run((X - X.mean()) / X.std(ddof=0), "alt1: standardized")
# Alt 2: PCA on time_series_data.csv *_inter columns averaged into 100-year bins
ts = pd.read_csv(D + "time_series_data.csv")
cols = [c for c in ts.columns if c.endswith("_inter") and not c.startswith("pollen")]
ts["BCE"] = (-ts.CE // 100 * 100).astype(int)
b = ts.groupby("BCE")[cols].mean().dropna().sort_index(ascending=False)
pca = PCA(n_components=2).fit(b)
sc = pd.DataFrame(pca.transform(b), index=b.index, columns=["PC1", "PC2"])
print("== alt2: time_series_data 100y bins, explained", pca.explained_variance_ratio_.round(3))
print(sc.loc[[c for c in sc.index if 1500 <= c <= 2400]].round(2))
