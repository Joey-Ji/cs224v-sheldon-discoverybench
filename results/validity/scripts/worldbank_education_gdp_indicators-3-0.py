# Validity check: worldbank_education_gdp_indicators-3-0 (education expenditure -> labor force (human capital) -> GNI per capita)
import pandas as pd, numpy as np, statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/worldbank_education_gdp_indicators/"
files = {"edu": "Adjusted_savings_education_expenditure_percentage_of_GNI.csv", "gni": "GNI_per_capita_constant_2015_USdollar.csv",
         "lfp": "Labor_force_participation_rate_total_percentage_of_total_population_ages_15+_modeled_ILO_estimate.csv"}
parts = []
for k, f in files.items():
    t = pd.read_csv(D + f, na_values=[".."])
    yrs = [c for c in t.columns if "[YR" in c]
    l = t.melt(id_vars=["Country Code"], value_vars=yrs, var_name="yr", value_name=k)
    l["year"] = l.yr.str[:4].astype(int); parts.append(l.drop(columns="yr").set_index(["Country Code", "year"]))
p = pd.concat(parts, axis=1).reset_index().rename(columns={"Country Code": "cc"})
print(p.dropna().groupby("cc").year.agg(["count", "min", "max"]).to_dict("index"))
# Natural: path a (edu -> lfp) and path b (lfp -> log gni, controlling edu), pooled with group FE, contemporaneous
a = p.dropna(subset=["edu", "lfp"]); b = p.dropna(subset=["edu", "lfp", "gni"])
ma = smf.ols("lfp ~ edu + C(cc)", a).fit(); mb = smf.ols("np.log(gni) ~ lfp + edu + C(cc)", b).fit()
print("natural a: lfp ~ edu: coef %.3f p %.4f n %d" % (ma.params.edu, ma.pvalues.edu, ma.nobs))
print("natural b: log gni ~ lfp + edu: lfp coef %.4f p %.4f; edu coef %.4f p %.4f n %d" % (mb.params.lfp, mb.pvalues.lfp, mb.params.edu, mb.pvalues.edu, mb.nobs))
for g, s in a.groupby("cc"):
    print(f"  {g}: corr(edu,lfp) = {np.corrcoef(s.edu, s.lfp)[0,1]:.3f} n={len(s)}")
for g, s in b.groupby("cc"):
    print(f"  {g}: corr(lfp,gni) = {np.corrcoef(s.lfp, s.gni)[0,1]:.3f} n={len(s)}")
# Alt1: add a linear year trend to both paths
ma1 = smf.ols("lfp ~ edu + C(cc) + year", a).fit(); mb1 = smf.ols("np.log(gni) ~ lfp + edu + C(cc) + year", b).fit()
print("alt1 +trend: a edu coef %.3f p %.4f; b lfp coef %.4f p %.4f" % (ma1.params.edu, ma1.pvalues.edu, mb1.params.lfp, mb1.pvalues.lfp))
