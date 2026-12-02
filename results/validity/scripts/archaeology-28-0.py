# Validity check: archaeology-28-0 -- century of simultaneous decline in MonumentCount, Copper&Gold, summed social capital
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/archaeology/"
c = pd.read_csv(D + "capital.csv", decimal=",")
c = c.sort_values("BCE", ascending=False).reset_index(drop=True)  # chronological order
c["social"] = c["ZCU_AU"] + c["Zamber"] + c["ZMonument"]  # domain knowledge #2
d = c[["BCE", "ZCU_AU", "ZMonument", "Zamber", "social"]].copy()
for col in ["ZCU_AU", "ZMonument", "Zamber", "social"]:
    d["d_" + col] = d[col].diff()
both = d[(d.d_ZCU_AU < 0) & (d.d_ZMonument < 0) & (d.d_social < 0)]
print("Natural spec: century-on-century change in capital.csv z-scores; rows where CopperGold, MonumentCount and social all fall")
print(both[["BCE", "d_ZCU_AU", "d_ZMonument", "d_social"]].to_string())
both = both.assign(total=both.d_ZCU_AU + both.d_ZMonument)
print("\nLargest joint decline at BCE =", both.loc[both.d_social.idxmin(), "BCE"])
