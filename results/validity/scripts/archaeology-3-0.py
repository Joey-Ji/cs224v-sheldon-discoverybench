# Validity check: archaeology-3-0 -- "In which century did the Depots peak?" gold: ~1100 BCE
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/archaeology/"
c = pd.read_csv(D + "capital.csv", decimal=",")
t = pd.read_csv(D + "time_series_data.csv")
m = c.ZHort.max()
print("capital.csv ZHort max z =", m, "at BCE", c.BCE[c.ZHort == m].tolist())
j = t.Depot_inter.idxmax()
print("time_series Depot_inter first max: CE", t.CE[j], "z =", t.Depot_inter[j])
