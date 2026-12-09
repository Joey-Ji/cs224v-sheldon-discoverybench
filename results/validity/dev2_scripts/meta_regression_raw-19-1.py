import pandas as pd
d=pd.read_csv([f for f in __import__('os').listdir('data') if f.startswith('meta-regression_study')][0] if False else 'data/meta-regression_study_data_heterogeneity_in_replication_projects.csv')
for p in ['ee','rpp']:
    s=d[d.project==p]
    print(p,len(s))
    for c in ['same_country','same_language']:
        print(s[c].value_counts(dropna=False,normalize=True).round(3).to_dict())
    print(pd.crosstab(s['experiment_country.o'],s['experiment_country.r']))
