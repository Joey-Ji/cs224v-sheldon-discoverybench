# Validity check: meta_regression_raw-18-2 -- share of Psychology replications run online
# Gold: EE 100% lab (orig & repl); Psychology 8.8% of replications online
import re, pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression_raw/"
r = pd.read_csv(D + "meta-regression_study_data_heterogeneity_in_replication_projects.csv")
s = pd.read_csv(D + "meta-regression_replication_success_data_heterogeneity_in_replication_projects.csv")
# Natural: study file, Psychology = RPP project; proportion online.r == 1
for p in ["rpp", "ee"]:
    g = r[r.project == p]
    print(p, "n", len(g), "online.r share", round(g["online.r"].mean(), 4), "online.o share", round(g["online.o"].mean(), 4))
psy = r[r.project.isin(["rpp", "ml1", "ml3"])]
print("all psych projects (rpp+ml1+ml3) online.r share", round(psy["online.r"].mean(), 4), "n", len(psy))
# Alt 1: join study file to replication-success file (domain knowledge says a join is needed)
def key(a):
    out = []
    for name in re.split(r"\s+and\s+", str(a)):
        toks = [t for t in re.split(r"[\s]+", name.strip()) if t]
        if not toks: continue
        ini = "".join(t[0] for t in toks[:-1] if t[0].isalpha())
        out.append((ini + " " + toks[-1]).strip())
    return ", ".join(out)
rp = r[r.project == "rpp"].copy(); rp["study"] = rp["authors.o"].map(key)
m = rp.merge(s[s.project == "Psychology"], on="study", how="inner").drop_duplicates("study")
print("joined Psychology studies", len(m), "online.r share", round(m["online.r"].mean(), 4), "count", int(m["online.r"].sum()))
