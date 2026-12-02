# Validity check: meta_regression_raw-4-0 -- mean number of authors, original vs replication, Experimental Economics
# Gold: original 2.7, replication 3.3
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression_raw/"
r = pd.read_csv(D + "meta-regression_study_data_heterogeneity_in_replication_projects.csv")
ee = r[r.project == "ee"]
print("n", len(ee), "mean n_authors.o", round(ee["n_authors.o"].mean(), 3), "mean n_authors.r", round(ee["n_authors.r"].mean(), 3))
