# Validity check: worldbank_education_gdp_indicators-0-1 -- education expenditure -> GNI per capita in developing country groups
import pandas as pd
import statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/worldbank_education_gdp_indicators/"

def load(fname, name):
    x = pd.read_csv(D + fname).melt(id_vars=["Country Group", "Country Code"], var_name="year", value_name=name)
    x["year"] = x.year.str[:4].astype(int)
    x[name] = pd.to_numeric(x[name], errors="coerce")
    return x.drop(columns="Country Group").rename(columns={"Country Code": "grp"})

p = load("Adjusted_savings_education_expenditure_percentage_of_GNI.csv", "edu").merge(
    load("GNI_per_capita_constant_2015_USdollar.csv", "gni"), on=["grp", "year"])
p = p.dropna().sort_values(["grp", "year"])
print("n per group:", p.groupby("grp").size().to_dict(), "years:", p.year.min(), "-", p.year.max())

def ols(f, data, label):
    m = smf.ols(f, data.dropna(subset=[c for c in ["edu", "gni", "d_edu", "d_lgni", "edu_l1", "lgni"] if c in f])).fit()
    terms = [t for t in m.params.index if t != "Intercept" and not t.startswith("C(")]
    print(f"  [{label}] {f} n={int(m.nobs)} R2={m.rsquared:.2f} " + "; ".join(f"{t}={m.params[t]:.3f} (p={m.pvalues[t]:.3g})" for t in terms))

print("Natural: pooled OLS gni ~ edu with group fixed effects (levels)")
ols("gni ~ edu + C(grp)", p, "pooled FE")
for g, x in p.groupby("grp"):
    ols("gni ~ edu", x, g)
import numpy as np
p["lgni"] = np.log(p.gni)
p["d_lgni"] = p.groupby("grp")["lgni"].diff(); p["d_edu"] = p.groupby("grp")["edu"].diff()
p["edu_l1"] = p.groupby("grp")["edu"].shift(1)
print("\nAlt1: first differences, GNI growth on change in edu, group FE")
ols("d_lgni ~ d_edu + C(grp)", p, "FD")
print("Alt2: log GNI on lagged edu + linear year trend, group FE")
ols("lgni ~ edu_l1 + year + C(grp)", p, "lag+trend")
