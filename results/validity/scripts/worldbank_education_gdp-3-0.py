# Validity check: worldbank_education_gdp-3-0 -- education expenditure -> labor force (human capital) -> GNI per capita
import pandas as pd
import statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/worldbank_education_gdp/"
d = pd.read_csv(D + "worldbank_education_gdp.csv")
codes = {"NY.GNP.PCAP.KD": "gni", "NY.ADJ.AEDU.GN.ZS": "edu", "NE.EXP.GNFS.KD.ZG": "exports",
         "SE.PRM.ENRR": "prim", "SE.SEC.ENRR": "sec", "SL.TLF.CACT.ZS": "labor"}
long = d.melt(id_vars=["Country Group", "Country Code", "Series Name", "Series Code"], var_name="year", value_name="v")
long["year"] = long.year.str[:4].astype(int)
long["v"] = pd.to_numeric(long.v, errors="coerce")
p = long.assign(s=long["Series Code"].map(codes)).pivot_table(index=["Country Code", "year"], columns="s", values="v").reset_index()
p = p.rename(columns={"Country Code": "grp"})
print("Non-missing counts:\n", p.groupby("grp")[list(codes.values())].count())

def ols(f, data, label):
    data = data.dropna(subset=[c for c in ["edu", "labor", "gni", "d_edu", "d_labor", "d_gni", "edu_l1"] if c in f])
    m = smf.ols(f, data).fit()
    terms = [t for t in m.params.index if t != "Intercept" and not t.startswith("C(")]
    print(f"  [{label}] {f}  n={int(m.nobs)} " + "; ".join(f"{t}={m.params[t]:.3f} (p={m.pvalues[t]:.3g})" for t in terms))

print("\nNatural: pooled OLS with group fixed effects, levels")
ols("labor ~ edu + C(grp)", p, "step1 labor~edu")
ols("gni ~ labor + C(grp)", p, "step2 gni~labor")
ols("gni ~ edu + C(grp)", p, "total gni~edu")
print("\nPer-group levels:")
for g, x in p.groupby("grp"):
    ols("labor ~ edu", x, f"{g} labor~edu"); ols("gni ~ labor", x, f"{g} gni~labor")
print("\nAlt1: first differences (DK flags autoregression), group FE")
p = p.sort_values(["grp", "year"])
for c in ["edu", "labor", "gni"]:
    p["d_" + c] = p.groupby("grp")[c].diff()
ols("d_labor ~ d_edu + C(grp)", p, "step1 FD")
ols("d_gni ~ d_labor + C(grp)", p, "step2 FD")
print("\nAlt2: one-year lag of edu, levels, group FE")
p["edu_l1"] = p.groupby("grp")["edu"].shift(1)
ols("labor ~ edu_l1 + C(grp)", p, "step1 lag")
