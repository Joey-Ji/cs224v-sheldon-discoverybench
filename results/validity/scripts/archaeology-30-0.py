# Validity check: archaeology-30-0 (first century where pottery decoration rises while pottery form falls)
import pandas as pd, numpy as np
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/archaeology/"
df = pd.read_csv(D + "capital.csv", decimal=",")[["BCE", "ZKeform", "Zkeverz"]]
df = df.sort_values("BCE", ascending=False).reset_index(drop=True)  # chronological order
df["d_form"] = df.ZKeform.diff(); df["d_dec"] = df.Zkeverz.diff()
print(df.to_string(index=False))
opp = df[(df.d_dec > 0) & (df.d_form < 0)]
print("Natural (capital.csv, any opposite move: dec up, form down): first at", opp.BCE.iloc[0] if len(opp) else None, "BCE")
big = df[(df.d_dec > 0.5) & (df.d_form < -0.5)]
print("With |change|>0.5 z: first at", big.BCE.iloc[0] if len(big) else None)
# Alt 1: time_series_data, 100-year bin means of interpolated series
ts = pd.read_csv(D + "time_series_data.csv")
ts["BCE"] = (-ts.CE // 100 * 100).astype(int)
b = ts.groupby("BCE")[["PotteryForm_inter", "PotteryDecoration_inter"]].mean().sort_index(ascending=False)
db = b.diff()
o2 = db[(db.PotteryDecoration_inter > 0) & (db.PotteryForm_inter < 0)]
print("Alt1 (time series bins) opposite moves at:", o2.index.tolist()[:5])
