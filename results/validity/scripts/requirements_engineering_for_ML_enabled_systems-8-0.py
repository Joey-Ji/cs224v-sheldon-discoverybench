# Validity check: requirements_engineering_for_ML_enabled_systems-8-0 (two least-used requirement documentation formats, bootstrapped %)
import pandas as pd, numpy as np
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/requirements_engineering_for_ML_enabled_systems/"
d = pd.read_csv(D + "requirements_engineering_for_ML-enabled_systems.csv")
cols = [c for c in d.columns if c.startswith("Q10_ML_Documentation_") and not c.endswith("_Free") and c != "Q10_ML_Documentation_Not_Documented"]
v = d[d[cols[0]] != "-77"]  # -77 = not asked / NA
X = (v[cols] == "quoted").astype(int)
rng = np.random.default_rng(0)
def boot(X, B=1000):
    idx = rng.integers(0, len(X), (B, len(X)))
    bs = np.stack([X.values[i].mean(0) for i in idx]) * 100
    return pd.DataFrame({"pct": X.mean().values * 100, "boot_mean": bs.mean(0), "lo": np.percentile(bs, 2.5, 0), "hi": np.percentile(bs, 97.5, 0)}, index=[c.replace("Q10_ML_Documentation_", "") for c in cols])
print("Natural: pct of valid respondents (n=%d) quoting each format" % len(v))
print(boot(X).sort_values("pct").round(3))
# Alt1: denominator = respondents who quoted at least one format
X1 = X[X.sum(1) > 0]
print("Alt1: among respondents quoting >=1 format (n=%d)" % len(X1)); print(boot(X1).sort_values("pct").round(3).head(4))
# Alt2: share of all format mentions
print("Alt2: share of all mentions (total %d):" % X.values.sum()); print((X.sum() / X.values.sum() * 100).sort_values().round(3).head(4))
