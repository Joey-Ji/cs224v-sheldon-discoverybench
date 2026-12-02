# Validity check: introduction_pathways_non-native_plants-0-2 -- gardening replaced agriculture as main pathway over time
import pandas as pd
from scipy.stats import chi2_contingency
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/introduction_pathways_non-native_plants/"
t = pd.read_csv(D + "temporal_trends_contingency_table.csv", sep="\t")
order = ["Before 1500", "1501-1900", "1901-1984", "1985-2019"]
ct = t.pivot(index="introduction.period", columns="pathway", values="n").loc[order]
print(ct)
share = ct.div(ct.sum(axis=1), axis=0).round(3)
print("\nShare per period:\n", share)
print("\nMain pathway per period:", ct.idxmax(axis=1).to_dict())
chi2, p, dof, _ = chi2_contingency(ct)
print(f"\nChi-square period x pathway: chi2={chi2:.1f}, dof={dof}, p={p:.2e}")
