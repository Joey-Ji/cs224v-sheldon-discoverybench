# Validity check: nls_incarceration-9-0 -- did white females have the highest average wealth in 1996 (33450)?
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/nls_incarceration/"
d = pd.read_csv(D + "nls_incarceration_processed.csv")
pd.set_option("display.width", 200)
print("Natural: mean composite_wealth_1996 by race x sex")
g = d.groupby(["race", "sex"])["composite_wealth_1996"].mean().round(1).sort_values(ascending=False)
print(g, "\nhighest:", g.index[0])
print("\nFor reference, means for all three years:")
print(d.groupby(["race", "sex"])[["composite_wealth_1985", "composite_wealth_1990", "composite_wealth_1996"]].mean().round(1))
