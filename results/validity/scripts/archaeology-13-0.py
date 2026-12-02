# Validity check: archaeology-13-0 -- highest growth phase between 2000 BCE and 1100 BCE
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/archaeology/"
t = pd.read_csv(D + "time_series_data.csv")
w = t[(t.CE >= -2000) & (t.CE <= -1100)].copy()
# 100-year bins labelled by start year (e.g. -1500 covers -1500..-1401)
w["bin"] = (w.CE // 100) * 100
print("Natural spec: growth rate = pollen_grate_100 (domain knowledge #6), mean per 100-year bin")
g = w.groupby("bin")["pollen_grate_100"].mean()
print(g.to_string())
print("max bin:", g.idxmax())
print("\nTop-3 bins:", g.sort_values(ascending=False).head(3).index.tolist())
# Alt 1: KDE growth rate of radiocarbon dates (g_all_mean)
g2 = w.groupby("bin")["g_all_mean"].mean()
print("\nAlt1 g_all_mean per bin:\n", g2.to_string(), "\nmax bin:", g2.idxmax())
# Alt 2: 200-year windows of pollen_grate_100
w["bin2"] = (w.CE // 200) * 200
g3 = w.groupby("bin2")["pollen_grate_100"].mean()
print("\nAlt2 200-yr windows:\n", g3.to_string(), "\nmax:", g3.idxmax())
