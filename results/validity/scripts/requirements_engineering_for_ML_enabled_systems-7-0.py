# Validity check: requirements_engineering_for_ML_enabled_systems-7-0
# Gold: 16.917% (95% CI [16.632, 17.201]) of respondents say requirements are not documented at all (bootstrapped)
import numpy as np, pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/requirements_engineering_for_ML_enabled_systems/"
d = pd.read_csv(D + "requirements_engineering_for_ML-enabled_systems.csv")
COLS = ["Not_Documented", "Vision_Document", "Prototypes", "Requirements_Lists", "Data_Models"]
rng = np.random.default_rng(0)
def report(sub, label):
    print(f"[{label}]")
    for c in COLS:
        s = sub["Q10_ML_Documentation_" + c]
        s = s[~s.astype(str).str.startswith("-")]          # drop -77 / negative = NA
        x = (s == "quoted").to_numpy(float)
        boots = np.array([rng.choice(x, len(x)).mean() for _ in range(1000)])
        # two CI flavours: percentile CI of the proportion, and CI of the bootstrap mean (narrow, as in gold)
        lo, hi = np.percentile(boots, [2.5, 97.5]) * 100
        se_mean = boots.std() / np.sqrt(len(boots)) * 100
        print(f"  {c}: {x.sum():.0f}/{len(x)} = {100*x.mean():.3f}%  pct-CI [{lo:.2f},{hi:.2f}]  "
              f"boot-mean {100*boots.mean():.3f}% +/- {1.96*se_mean:.3f}")
# Natural: all respondents with a valid Q10 answer
report(d, "natural: valid Q10 answers")
# Alt 1: only completed surveys
report(d[d.Status.str.startswith("Completed")], "alt1: completed surveys only")
# Alt 2: denominator = all 276 respondents
print("[alt2: denominator all respondents]", {c: round(100 * (d["Q10_ML_Documentation_" + c] == "quoted").mean(), 3) for c in COLS})
