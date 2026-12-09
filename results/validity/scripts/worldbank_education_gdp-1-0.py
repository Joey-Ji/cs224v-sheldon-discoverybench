# Validity check: worldbank_education_gdp-1-0 (education expenditure vs GNI per capita, SSA and LMC aggregates)
import pandas as pd, numpy as np, statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/worldbank_education_gdp/"
d = pd.read_csv(D + "worldbank_education_gdp.csv", na_values=[".."])
yrs = [c for c in d.columns if "[YR" in c]
long = d.melt(id_vars=["Country Code", "Series Code"], value_vars=yrs, var_name="yr")
long["year"] = long.yr.str[:4].astype(int)
p = long.pivot_table(index=["Country Code", "year"], columns="Series Code", values="value").reset_index()
p = p.rename(columns={"NY.GNP.PCAP.KD": "gni", "NY.ADJ.AEDU.GN.ZS": "edu", "SL.TLF.CACT.ZS": "lfp", "SE.PRM.ENRR": "prim", "SE.SEC.ENRR": "sec", "NE.EXP.GNFS.KD.ZG": "exp", "Country Code": "cc"})
q = p.dropna(subset=["gni", "edu"])
print("obs with gni & edu:", q.groupby("cc").year.agg(["count", "min", "max"]).to_dict("index"))
# Natural: pooled OLS log GNI per capita on education expenditure with group fixed effects
m = smf.ols("np.log(gni) ~ edu + C(cc)", q).fit()
print("natural pooled FE: edu coef = %.4f p = %.4f n = %d" % (m.params.edu, m.pvalues.edu, m.nobs))
# per-group simple correlations
for g, s in q.groupby("cc"):
    r = np.corrcoef(s.edu, s.gni)[0, 1]; mm = smf.ols("np.log(gni) ~ edu", s).fit()
    print(f"  {g}: corr(edu,gni) = {r:.3f}; slope = {mm.params.edu:.4f} p = {mm.pvalues.edu:.4f} n = {len(s)}")
# Alt1: add linear time trend (spurious-trend control)
m1 = smf.ols("np.log(gni) ~ edu + C(cc) + year", q).fit()
print("alt1 + year trend: edu coef = %.4f p = %.4f" % (m1.params.edu, m1.pvalues.edu))
# Alt2: first differences (growth in GNI pc on change in edu)
q = q.sort_values(["cc", "year"]).copy()
q["dlg"] = q.groupby("cc").gni.transform(lambda s: np.log(s).diff()); q["dedu"] = q.groupby("cc").edu.diff()
m2 = smf.ols("dlg ~ dedu + C(cc)", q.dropna(subset=["dlg", "dedu"])).fit()
print("alt2 first differences: dedu coef = %.4f p = %.4f" % (m2.params.dedu, m2.pvalues.dedu))
