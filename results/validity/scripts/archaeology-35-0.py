# Validity check: archaeology-35-0 -- "What centuries are the period of highest growth?" gold: 4000-3900 BCE
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/archaeology/"
t = pd.read_csv(D + "time_series_data.csv")
# Natural: growth rate is defined in metadata as pollen_grate_100; take its peak
j = t.pollen_grate_100.idxmax()
print("pollen_grate_100 peak: CE", t.CE[j], "value", round(t.pollen_grate_100[j], 5))
print("top 5 years:", t.nlargest(5, "pollen_grate_100")[["CE", "pollen_grate_100"]].values.tolist())
# Alt 1: mean growth rate per 100-year bin (metadata: 'time series analysis done in 100-year bins')
t["bin_start_CE"] = (t.CE // 100) * 100
g = t.groupby("bin_start_CE").pollen_grate_100.mean().sort_values(ascending=False)
print("top 100-yr bins by mean growth (bin start CE):"); print(g.head(5).round(5))
# Alt 2: KDE growth rate of archaeological dates (g_all_mean)
k = t.g_all_mean.idxmax()
print("g_all_mean peak: CE", t.CE[k], "value", round(t.g_all_mean[k], 5))
