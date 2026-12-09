import pandas as pd
from scipy import stats
d=pd.read_csv('data/nls_raw.csv')
s=d['Sex of respondent, 1979'];g=d['Highest grade completed, 1979']
print(s.value_counts(),g.describe())
print(d.columns[d.columns.str.contains('degree|Degree')].tolist())
g=g.where(g<=20)
for t in (12,):
    c=(g>=t).groupby(s).mean();print(t,c)
    print(stats.ttest_ind(g[s==1].dropna(),g[s==2].dropna()), g.groupby(s).mean())
