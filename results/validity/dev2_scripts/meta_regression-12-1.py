import pandas as pd
d=pd.read_csv('data/meta-regression_joined_data_heterogeneity_in_replication_projects.csv')
print(d['project.x'].value_counts())
p=d[d['project.x'].str.contains('Psych',na=False)]
print(len(p))
for c in ['compensation.o','compensation.r']:
    print(p[c].value_counts(dropna=False)); print(p[c].value_counts(normalize=True,dropna=False))
