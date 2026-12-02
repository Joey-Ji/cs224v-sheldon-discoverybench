# Validity check: meta_regression-0-3 -- which factor in EE is 0.57 (original) vs 0.31 (replication) on Fisher-z? gold: effect estimate
# Gold: EE 0.57 vs 0.31; Psychology 0.50 vs 0.24 (original > replication)
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression/"
j = pd.read_csv(D + "meta-regression_joined_data_heterogeneity_in_replication_projects.csv")
# Natural: mean of fiso and fisr per project in the joined table (all rows)
print(j.groupby("project.x")[["fiso", "fisr"]].agg(["mean", "count"]).round(3))
# Alt 1: deduplicate to one row per study (joined data may repeat a study across labs)
u = j.drop_duplicates(subset=["study", "project.x"])
print("rows", len(j), "unique studies", len(u))
print(u.groupby("project.x")[["fiso", "fisr"]].mean().round(3))
