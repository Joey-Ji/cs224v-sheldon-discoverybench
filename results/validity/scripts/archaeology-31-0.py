# Validity check: archaeology-31-0 (century when pottery decoration diversity reaches highest sustained values)
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/archaeology/"
df = pd.read_csv(D + "capital.csv", decimal=",")[["BCE", "Zkeverz"]].sort_values("BCE", ascending=False)
mx = df.Zkeverz.max()
at_max = df[df.Zkeverz == mx]
print("Natural (capital.csv): max decoration z =", mx, "held at BCE", at_max.BCE.tolist())
# onset of the final run at the maximum
print("Onset of sustained max:", at_max.BCE.max(), "BCE; run length", len(at_max), "centuries")
ts = pd.read_csv(D + "time_series_data.csv")
ts["BCE"] = (-ts.CE // 100 * 100).astype(int)
b = ts.groupby("BCE")["PotteryDecoration_inter"].mean().sort_index(ascending=False)
print("Alt1 (time series 100y bins) top bins:", b.sort_values(ascending=False).head(6).round(2).to_dict())
