# Validity check: meta_regression_raw-3-2 (mean citations of original studies, Experimental Economics vs Psychology)
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression_raw/"
d = pd.read_csv(D + "meta-regression_study_data_heterogeneity_in_replication_projects.csv")
for lab, sub in [("natural all rows", d), ("alt1 drop==False", d[d["drop"] == False])]:
    for p in ["ee", "rpp"]:
        s = sub[sub.project == p]
        print(f"{lab}: {p} n={len(s)} mean citations={s.citations.mean():.1f} median={s.citations.median():.1f}")
