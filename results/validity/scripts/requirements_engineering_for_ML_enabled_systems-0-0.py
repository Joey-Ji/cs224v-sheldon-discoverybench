# Validity check: requirements_engineering_for_ML_enabled_systems-0-0 -- roles addressing ML requirements (Q8), bootstrapped proportions
import numpy as np, pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/requirements_engineering_for_ML_enabled_systems/"
d = pd.read_csv(D + "requirements_engineering_for_ML-enabled_systems.csv")
cols = [c for c in d.columns if c.startswith("Q8_ML_Addressing_") and not c.endswith("_Free")]
rng = np.random.default_rng(0)

def boot(x, B=1000):
    means = np.array([rng.choice(x, len(x), replace=True).mean() for _ in range(B)])
    m = means.mean(); se = means.std(ddof=1) / np.sqrt(B)  # CI of the bootstrap mean (the narrow CI style the gold reports)
    return 100 * m, 100 * (m - 1.96 * se), 100 * (m + 1.96 * se), 100 * np.percentile(means, 2.5), 100 * np.percentile(means, 97.5)

def run(df, label):
    print(f"\n[{label}] n={len(df)}")
    rows = []
    for c in cols:
        x = df[c][~df[c].isin(["-77", "-99", "-66"])]
        x = (x == "quoted").astype(float).values
        m, lo, hi, plo, phi = boot(x)
        rows.append((c.replace("Q8_ML_Addressing_", ""), len(x), 100 * x.mean(), m, lo, hi, plo, phi))
    out = pd.DataFrame(rows, columns=["role", "n", "raw%", "boot%", "ci_mean_lo", "ci_mean_hi", "pct2.5", "pct97.5"]).sort_values("raw%", ascending=False)
    print(out.round(3).to_string(index=False))

run(d, "Natural: Q8 'quoted' share, excluding -77/-99/-66")
run(d[d.Status.str.startswith("Completed")], "Alt1: completed responses only")
