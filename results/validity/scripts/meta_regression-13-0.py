# Validity check: meta_regression-13-0 (subject types in original vs replication, Experimental Economics)
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression/"
df = pd.read_csv(D + "meta-regression_joined_data_heterogeneity_in_replication_projects.csv")
ee = df[df["project.x"] == "Experimental Economics"]
print("Natural: original subjects share\n", (ee["subjects.o"].value_counts(normalize=True) * 100).round(1))
print("replication subjects share\n", (ee["subjects.r"].value_counts(normalize=True) * 100).round(1))
