import pandas as pd
d=pd.read_csv('data/meta-regression_study_data_heterogeneity_in_replication_projects.csv')
e=d[d.project=='ee']
print(len(e))
for s in 'or':
    print(s,e['author_citations_avg.'+s].mean(),e['author_citations_max.'+s].max(),e['author_citations_max.'+s].mean())
print(e.drop_duplicates('id')[['author_citations_avg.o','author_citations_avg.r']].mean())
