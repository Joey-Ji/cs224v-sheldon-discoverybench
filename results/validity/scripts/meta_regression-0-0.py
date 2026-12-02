# Validity check: meta_regression-0-0 -- original vs replication effect size (Fisher-z) by domain
import pandas as pd
from scipy.stats import wilcoxon, ttest_rel
D = "/Users/joey/VScode/StanfordCS/CS 224V/project/discoverybench/discoverybench/real/test/meta_regression/"
j = pd.read_csv(D + "meta-regression_joined_data_heterogeneity_in_replication_projects.csv")
print("Natural: mean fiso vs fisr per project.x")
for proj, g in j.groupby("project.x"):
    print(f"{proj}: n={len(g)} fiso={g.fiso.mean():.3f} fisr={g.fisr.mean():.3f} paired t p={ttest_rel(g.fiso, g.fisr).pvalue:.3g} wilcoxon p={wilcoxon(g.fiso, g.fisr).pvalue:.3g}")
