import pandas as pd
d=pd.read_csv('data/meta-regression_study_data_heterogeneity_in_replication_projects.csv')
e=d[d.project=='ee']
print(len(e))
print(e['subjects.r'].value_counts(dropna=False))
print(e['subjects.o'].value_counts(dropna=False))
print(e['subjects.r'].value_counts(normalize=True))
print(e['subjects.o'].value_counts(normalize=True))
