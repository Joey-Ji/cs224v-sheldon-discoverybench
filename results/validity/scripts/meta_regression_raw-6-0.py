# Validity check: meta_regression_raw-6-0 -- author citation metrics, original vs replication, by domain
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression_raw/"
s = pd.read_csv(D + "meta-regression_study_data_heterogeneity_in_replication_projects.csv")
cols = ["author_citations_avg.o", "author_citations_avg.r", "author_citations_max.o", "author_citations_max.r"]
print("Natural: study data, drop==False, mean of citation columns by project")
print(s[s["drop"] == False].groupby("project")[cols].mean().round(0))
print("\nAlt1: all rows")
print(s.groupby("project")[cols].mean().round(0))
