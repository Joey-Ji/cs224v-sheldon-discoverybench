import pandas as pd
d=pd.read_csv('data/meta-regression_study_data_heterogeneity_in_replication_projects.csv')
print(d.groupby('project')[['power.o','power_planned.r','power.r']].agg(['mean','count']).T)
