# Validity check: meta_regression-18-1 -- share of Experimental Economics studies conducted in a lab
# Gold: EE 100% lab (orig & repl); Psychology 8.8% of replications online
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression/"
j = pd.read_csv(D + "meta-regression_joined_data_heterogeneity_in_replication_projects.csv")
# Natural: share of online.o / online.r == 1 per project
print(j.groupby("project.x")[["online.o", "online.r"]].agg(["mean", "sum", "count"]).round(4))
print("EE lab share orig/repl:", 1 - j[j["project.x"] == "Experimental Economics"][["online.o", "online.r"]].mean().values)
