import pandas as pd
d=pd.read_csv('data/meta-regression_joined_data_heterogeneity_in_replication_projects.csv')
e=d[d['project.x'].str.contains('Econ',case=False,na=False)]
print(len(e),e['project.x'].unique())
print(e['experiment_country.r'].value_counts(normalize=True,dropna=False))
print(e['us_lab.r'].value_counts(normalize=True,dropna=False))
print(e['experiment_country.o'].value_counts(normalize=True,dropna=False))
