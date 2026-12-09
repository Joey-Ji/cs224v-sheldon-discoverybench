# Validity check: meta_regression-16-1 -- share of Psychology original/replication studies run in the US
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression/"
j = pd.read_csv(D + "meta-regression_joined_data_heterogeneity_in_replication_projects.csv")
p = j[j["project.x"] == "Psychology"]
print("n =", len(p))
for c in ["experiment_country.o", "experiment_country.r"]:
    vc = (p[c].value_counts(normalize=True) * 100).round(1)
    print(c, "top:", vc.index[0], vc.iloc[0], "| next:", vc.iloc[1:3].to_dict())
print("us_lab.o %:", round(100 * p["us_lab.o"].mean(), 1), "us_lab.r %:", round(100 * p["us_lab.r"].mean(), 1))
