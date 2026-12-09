# Validity check: meta_regression-4-0 (mean number of authors, original vs replication, Experimental Economics)
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression/"
df = pd.read_csv(D + "meta-regression_joined_data_heterogeneity_in_replication_projects.csv")
print(df["project.x"].value_counts())
ee = df[df["project.x"] == "Experimental Economics"]
print("Natural (all EE rows): n =", len(ee), "orig mean =", round(ee["n_authors.o"].mean(), 2), "repl mean =", round(ee["n_authors.r"].mean(), 2))
u = ee.drop_duplicates("study")
print("Alt1 (one row per study): n =", len(u), "orig =", round(u["n_authors.o"].mean(), 2), "repl =", round(u["n_authors.r"].mean(), 2))
