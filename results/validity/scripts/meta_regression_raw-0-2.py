# Validity check: meta_regression_raw-0-2 -- mean Fisher-z effect, original vs replication, in Psychology (and EE)
# Gold: EE 0.57 vs 0.31; Psychology 0.50 vs 0.24
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression_raw/"
s = pd.read_csv(D + "meta-regression_replication_success_data_heterogeneity_in_replication_projects.csv")
# Natural: the replication-success file already holds fiso/fisr per study; mean by project
print(s.groupby("project")[["fiso", "fisr"]].agg(["mean", "count"]).round(3))
# Alt 1: study-level file -> Fisher-z of effect_size.o / effect_size.r (standardized r), by project
r = pd.read_csv(D + "meta-regression_study_data_heterogeneity_in_replication_projects.csv")
import numpy as np
r["zo"] = np.arctanh(r["effect_size.o"].clip(-0.999, 0.999)); r["zr"] = np.arctanh(r["effect_size.r"].clip(-0.999, 0.999))
print(r.groupby("project")[["zo", "zr"]].mean().round(3))
