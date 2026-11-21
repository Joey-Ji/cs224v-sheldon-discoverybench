"""Post-hoc follow-up checks from the review of the audit (PROTOCOL.md, Deviation 4).

Usage: .venv/bin/python audit/followup_checks.py

1. meta_regression_raw-3-2: which subset gives the gold's Psychology citation figure (84)?
2. nls_incarceration-10-0: is the 1996 result caused by missing wealth values coded as 0?
3. introduction_pathways_non-native_plants-1-0: does the verdict depend on which of the 9 urban
   measures is used, or on how "proportion of gardening plants" is defined?
"""
import pandas as pd
from scipy import stats

D = "discoverybench/discoverybench/real/test"

print("1. meta_regression_raw-3-2: mean citations of original studies (gold: Psychology 84, Economics 80)")
s = pd.read_csv(f"{D}/meta_regression_raw/meta-regression_study_data_heterogeneity_in_replication_projects.csv",
                low_memory=False)
psych = s[s.discipline != "Economics"]
rpp, ee = s[s.project == "rpp"].citations, s[s.project == "ee"].citations
print(f"   Economics (project ee)                  {ee.mean():7.1f}  n={len(ee)}")
print(f"   Psychology, RPP project only            {rpp.mean():7.1f}  n={len(rpp)}")
print(f"   Psychology, all projects, one per study {psych.drop_duplicates('title').citations.mean():7.1f}  "
      f"n={psych.title.nunique()}")
print(f"   RPP vs Economics: Mann-Whitney p={stats.mannwhitneyu(rpp, ee).pvalue:.2f}")

print("\n2. nls_incarceration-10-0: 1996 wealth by race, raw file vs processed file")
raw = pd.read_csv(f"{D}/nls_raw/nls_raw.csv", low_memory=False)
race = raw["Racial/ethnic cohort, 1979"].map({1: "hispanic", 2: "black", 3: "white"})   # NLSY79 coding
w = pd.to_numeric(raw["Family net wealth, 1996 (key data point)"], errors="coerce")
proc = pd.read_csv(f"{D}/nls_incarceration/nls_incarceration_processed.csv")
proc["race"] = proc.race.replace("hipanic", "hispanic")
print(pd.DataFrame({
    "raw: share missing": w.isna().groupby(race).mean().round(2),
    "raw: median (non-missing)": w.groupby(race).median(),
    "processed: share == 0": (proc.composite_wealth_1996 == 0).groupby(proc.race).mean().round(2),
    "processed: median": proc.groupby("race").composite_wealth_1996.median(),
}).to_string())

print("\n3. introduction_pathways-1-0: Spearman rho of each urban measure with gardening plants")
v = pd.read_csv(f"{D}/introduction_pathways_non-native_plants/invaded_niche_pathways.csv", sep="\t")
nz = v[v["n.total"] > 0]
print("   measure            proportion, non-empty plots (n=191)   count, all plots (n=632)")
for c in [c for c in v.columns if c.startswith("urban")]:
    a = stats.spearmanr(nz[c], nz["n.gard"] / nz["n.total"])
    b = stats.spearmanr(v[c], v["n.gard"])
    print(f"   {c:18s} rho={a[0]:+.2f} p={a[1]:.2f}                     rho={b[0]:+.2f} p={b[1]:.0e}")
