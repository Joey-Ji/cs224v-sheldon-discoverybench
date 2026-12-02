# Validity check: requirements_engineering_for_ML_enabled_systems-10-0 -- system-level NFRs (Q11) considered important, bootstrapped
import numpy as np, pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/requirements_engineering_for_ML_enabled_systems/"
d = pd.read_csv(D + "requirements_engineering_for_ML-enabled_systems.csv")
cols = [c for c in d.columns if c.startswith("Q11_ML_NFRs_") and not c.endswith("_Free")]
rng = np.random.default_rng(0)
rows = []
for c in cols:
    x = d[c][~d[c].isin(["-77", "-99", "-66"])]
    x = (x == "quoted").astype(float).values
    means = np.array([rng.choice(x, len(x), replace=True).mean() for _ in range(1000)])
    m = means.mean(); se = means.std(ddof=1) / np.sqrt(len(means))
    rows.append((c.replace("Q11_ML_NFRs_", ""), len(x), 100 * x.mean(), 100 * m, 100 * (m - 1.96 * se), 100 * (m + 1.96 * se)))
out = pd.DataFrame(rows, columns=["nfr", "n", "raw%", "boot%", "ci_mean_lo", "ci_mean_hi"]).sort_values("raw%", ascending=False)
print("Natural: Q11 'quoted' share excluding -77, 1000 bootstrap resamples")
print(out.round(3).to_string(index=False))
sysrows = out[out.nfr.str.startswith("System")]
print("\nTop-2 System_* NFRs:", sysrows.nfr.head(2).tolist())
