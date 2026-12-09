# Validity check: meta_regression_raw-10-0 -- seniority of authors in Psychology original vs replication studies
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression_raw/"
s = pd.read_csv(D + "meta-regression_study_data_heterogeneity_in_replication_projects.csv")
r = pd.read_csv(D + "meta-regression_replication_success_data_heterogeneity_in_replication_projects.csv")

def key(a):  # "Adam L. Alter and Daniel M. Oppenheimer" -> "AL Alter, DM Oppenheimer"
    out = []
    for au in a.split(" and "):
        parts = au.replace(".", " ").split()
        out.append("".join(x[0] for x in parts[:-1]) + " " + parts[-1])
    return ", ".join(out)

def report(p, label):
    n = len(p)
    print(f"\n[{label}] n={n}")
    print(" seniority.o:", (p["seniority.o"].value_counts(normalize=True) * 100).round(1).to_dict())
    print(" seniority.r:", (p["seniority.r"].value_counts(normalize=True) * 100).round(1).to_dict())
    print(f" senior (Professor) original = {100*(p['seniority.o']=='Professor').mean():.1f}%; replication = {100*(p['seniority.r']=='Professor').mean():.1f}%")
    jr = p["seniority.r"].isin(["Assistant Professor", "Assistant", "Researcher"]).mean() * 100
    jr_ap = p["seniority.r"].isin(["Assistant Professor", "Associate Professor"]).mean() * 100
    print(f" junior (Assistant/Asst Prof/Researcher) replication = {jr:.1f}%; Asst+Assoc Prof replication = {jr_ap:.1f}%")

psy = s[s.project == "rpp"]
report(psy[psy["drop"] == False], "Natural: rpp rows, drop==False")
report(psy, "Alt1: all rpp rows")
psy = psy.assign(k=psy["authors.o"].map(key))
report(psy[psy.k.isin(set(r[r.project == "Psychology"].study)) & (psy["drop"] == False)], "Alt2: rpp joined to replication_success Psychology by author initials, drop==False")
