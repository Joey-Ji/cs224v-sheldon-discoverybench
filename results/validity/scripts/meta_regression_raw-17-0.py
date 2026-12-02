# Validity check: meta_regression_raw-17-0 (share of original / replication labs in the US, EE and Psychology)
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression_raw/"
d = pd.read_csv(D + "meta-regression_study_data_heterogeneity_in_replication_projects.csv")
for lab, sub in [("natural all rows", d), ("alt1 drop==False", d[d["drop"] == False])]:
    for p in ["ee", "rpp"]:
        s = sub[sub.project == p]
        print(f"{lab}: {p} n={len(s)} us_lab.o={100*s['us_lab.o'].mean():.1f}% us_lab.r={100*s['us_lab.r'].mean():.1f}%  "
              f"country.o==US {100*(s['experiment_country.o']=='USA').mean():.1f}% top country.o={s['experiment_country.o'].value_counts().index[0]}")
# Alt2: rpp studies that have a usable replication outcome (non-missing relative_es), i.e. those that survive the join
r = d[(d.project == "rpp") & d.relative_es.notna()]
print(f"alt2 rpp with relative_es: n={len(r)} us_lab.o={100*r['us_lab.o'].mean():.1f}% us_lab.r={100*r['us_lab.r'].mean():.1f}%")
