# Validity check: meta_regression-11-1 -- compensation type in Experimental Economics original and replication studies
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression/"
j = pd.read_csv(D + "meta-regression_joined_data_heterogeneity_in_replication_projects.csv")
e = j[j["project.x"] == "Experimental Economics"]
print("n =", len(e))
print("compensation.o:", e["compensation.o"].value_counts(dropna=False).to_dict())
print("compensation.r:", e["compensation.r"].value_counts(dropna=False).to_dict())
