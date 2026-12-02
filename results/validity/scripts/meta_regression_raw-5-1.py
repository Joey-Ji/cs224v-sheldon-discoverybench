# Validity check: meta_regression_raw-5-1 -- average/max author citations, Psychology original vs replication
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression_raw/"
s = pd.read_csv(D + "meta-regression_study_data_heterogeneity_in_replication_projects.csv")
r = pd.read_csv(D + "meta-regression_replication_success_data_heterogeneity_in_replication_projects.csv")
cols = ["author_citations_avg.o", "author_citations_avg.r", "author_citations_max.o", "author_citations_max.r"]

def key(a):
    out = []
    for au in a.split(" and "):
        parts = au.replace(".", " ").split()
        out.append("".join(x[0] for x in parts[:-1]) + " " + parts[-1])
    return ", ".join(out)

psy = s[s.project == "rpp"]
print("Natural: rpp, drop==False, n=", (psy["drop"] == False).sum())
print(psy[psy["drop"] == False][cols].mean().round(0).to_dict())
print("Alt1: all rpp rows, n=", len(psy)); print(psy[cols].mean().round(0).to_dict())
psy = psy.assign(k=psy["authors.o"].map(key))
j = psy[psy.k.isin(set(r[r.project == "Psychology"].study)) & (psy["drop"] == False)]
print("Alt2: joined to replication_success Psychology by author initials, n=", len(j)); print(j[cols].mean().round(0).to_dict())
