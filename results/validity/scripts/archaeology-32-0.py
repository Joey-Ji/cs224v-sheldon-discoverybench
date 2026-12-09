# Validity check: archaeology-32-0 -- "In which century did the Axes & Celts peak?" gold: ~3300 BCE
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/archaeology/"
c = pd.read_csv(D + "capital.csv", decimal=",")
t = pd.read_csv(D + "time_series_data.csv")
# Natural: argmax of the Axes & Celts z-value in capital.csv (100-year bins)
i = c.ZBeil.idxmax()
print("capital.csv ZBeil peak: BCE", c.BCE[i], "z =", c.ZBeil[i])
print(c[["BCE", "ZBeil"]].iloc[8:14].to_string(index=False))
# Alt 1: interpolated series in time_series_data.csv
j = t.AxesCelts_inter.idxmax()
print("time_series AxesCelts_inter peak: CE", t.CE[j], "z =", t.AxesCelts_inter[j])
