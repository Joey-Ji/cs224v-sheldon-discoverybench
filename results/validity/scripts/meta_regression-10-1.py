# Validity check: meta_regression-10-1 (seniority of authors, original vs replication, Psychology)
import pandas as pd
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression/"
df = pd.read_csv(D + "meta-regression_joined_data_heterogeneity_in_replication_projects.csv")
ps = df[df["project.x"] == "Psychology"]
for c in ["seniority.o", "seniority.r"]:
    print("Natural:", c, "(n=%d)" % ps[c].notna().sum()); print((ps[c].value_counts(normalize=True) * 100).round(1))
# Senior = Professor; junior = everything else (Associate/Assistant Professor, Assistant, Researcher)
for c in ["seniority.o", "seniority.r"]:
    s = ps[c].dropna()
    print(c, "senior(Professor) %.1f%%  senior(Prof+Assoc) %.1f%%" % (100 * (s == "Professor").mean(), 100 * s.isin(["Professor", "Associate Professor"]).mean()))
s = ps["seniority.r"].dropna()
print("replication junior professors (Assistant+Associate Professor): %.1f%%" % (100 * s.isin(["Assistant Professor", "Associate Professor"]).mean()))
