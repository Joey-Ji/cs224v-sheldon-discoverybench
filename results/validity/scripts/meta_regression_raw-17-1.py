# Validity check: meta_regression_raw-17-1 -- share of US labs, original vs replication, EE and Psychology
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression_raw/"
s = pd.read_csv(D + "meta-regression_study_data_heterogeneity_in_replication_projects.csv")
r = pd.read_csv(D + "meta-regression_replication_success_data_heterogeneity_in_replication_projects.csv")

def key(a):
    out = []
    for au in a.split(" and "):
        parts = au.replace(".", " ").split()
        out.append("".join(x[0] for x in parts[:-1]) + " " + parts[-1])
    return ", ".join(out)

def show(df, label):
    g = df[df.project.isin(["ee", "rpp"])].groupby("project")[["us_lab.o", "us_lab.r"]].agg(["mean", "count"])
    print(f"\n[{label}]\n", (g * [100, 1, 100, 1]).round(1))

show(s[s["drop"] == False], "Natural: study data, drop==False, % US lab")
show(s, "Alt1: all rows")
s = s.assign(k=s["authors.o"].map(key))
psy_j = s[(s.project == "rpp") & s.k.isin(set(r[r.project == "Psychology"].study)) & (s["drop"] == False)]
show(pd.concat([s[(s.project == "ee") & (s["drop"] == False)], psy_j]), "Alt2: Psychology joined to replication_success by author initials")
