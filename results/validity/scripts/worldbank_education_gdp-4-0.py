# Validity check: worldbank_education_gdp-4-0
# Gold: as labor productivity rises, export growth (annual %) rises.
# No labor-productivity series exists; closest is labor force participation rate (SL.TLF.CACT.ZS).
import pandas as pd
import statsmodels.formula.api as smf
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/worldbank_education_gdp/"
w = pd.read_csv(D + "worldbank_education_gdp.csv")
yrs = [c for c in w.columns if "[YR" in c]
L = w.melt(id_vars=["Country Code", "Series Code"], value_vars=yrs, var_name="yr", value_name="v")
L["year"] = L.yr.str[:4].astype(int)
P = L.pivot_table(index=["Country Code", "year"], columns="Series Code", values="v").reset_index()
P = P.rename(columns={"NE.EXP.GNFS.KD.ZG": "exp_g", "SL.TLF.CACT.ZS": "lfp", "NY.ADJ.AEDU.GN.ZS": "edu",
                      "SE.PRM.ENRR": "prim", "SE.SEC.ENRR": "sec", "NY.GNP.PCAP.KD": "gni"})
print("non-missing lfp years per group:", P.dropna(subset=["lfp"]).groupby("Country Code").year.agg(["min", "max", "count"]).to_dict("index"))
# Natural: pooled OLS export growth ~ labor force participation + secondary enrollment + education spending + group FE
d = P.dropna(subset=["exp_g", "lfp", "sec", "edu"])
m = smf.ols("exp_g ~ lfp + sec + edu + C(Q('Country Code'))", d).fit()
print("[natural] n", len(d)); print(pd.DataFrame({"coef": m.params, "p": m.pvalues}).round(4))
# Alt 1: bivariate export growth ~ lfp
m = smf.ols("exp_g ~ lfp", d).fit()
print("[alt1 bivariate] lfp coef", round(m.params["lfp"], 4), "p", round(m.pvalues["lfp"], 4), "r", round(d.exp_g.corr(d.lfp), 3))
# Alt 2: labor productivity proxied by GNI per capita / LFP
d2 = P.dropna(subset=["exp_g", "gni", "lfp"]).copy(); d2["prod"] = d2.gni / (d2.lfp / 100)
m = smf.ols("exp_g ~ prod + C(Q('Country Code'))", d2).fit()
print("[alt2 GNIpc/LFP proxy] coef", round(m.params["prod"], 5), "p", round(m.pvalues["prod"], 4), "n", len(d2))
