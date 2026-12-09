# Validity check: worldbank_education_gdp_indicators-1-0
# Gold: positive relationship between education expenditure and GNI per capita in developing countries.
import pandas as pd
import statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/worldbank_education_gdp_indicators/"
def load(f, name):
    x = pd.read_csv(D + f)
    yrs = [c for c in x.columns if "[YR" in c]
    x = x.melt(id_vars=["Country Code"], value_vars=yrs, var_name="yr", value_name=name)
    x["year"] = x.yr.str[:4].astype(int); x[name] = pd.to_numeric(x[name], errors="coerce")
    return x.drop(columns="yr")
d = load("Adjusted_savings_education_expenditure_percentage_of_GNI.csv", "edu").merge(
    load("GNI_per_capita_constant_2015_USdollar.csv", "gni"), on=["Country Code", "year"])
d = d.dropna()
print(d.groupby("Country Code").year.agg(["min", "max", "count"]).to_dict("index"))
# Natural: LMC (developing countries per domain knowledge): OLS GNI per capita ~ education expenditure
l = d[d["Country Code"] == "LMC"]
m = smf.ols("gni ~ edu", l).fit()
print(f"[natural LMC] coef {m.params['edu']:.1f} p={m.pvalues['edu']:.3g} r={l.gni.corr(l.edu):.3f} n={len(l)}")
# Alt 1: both groups pooled with group FE
m = smf.ols("gni ~ edu + C(Q('Country Code'))", d).fit()
print(f"[alt1 pooled FE] coef {m.params['edu']:.1f} p={m.pvalues['edu']:.3g}")
for g, s in d.groupby("Country Code"):
    print(f"  r({g}) = {s.gni.corr(s.edu):.3f}")
# Alt 2: LMC with linear time trend (both series trend upward)
m = smf.ols("gni ~ edu + year", l).fit()
print(f"[alt2 LMC + trend] coef {m.params['edu']:.1f} p={m.pvalues['edu']:.3g}")
