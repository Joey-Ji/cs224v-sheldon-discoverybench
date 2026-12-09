# Validity check: meta_regression_raw-7-1 (ratio of male authors, original vs replication, Experimental Economics)
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression_raw/"
d = pd.read_csv(D + "meta-regression_study_data_heterogeneity_in_replication_projects.csv")
ee = d[d.project == "ee"]
print("Natural (project==ee, n=%d): mean authors_male.o = %.3f, authors_male.r = %.3f" % (len(ee), ee["authors_male.o"].mean(), ee["authors_male.r"].mean()))
