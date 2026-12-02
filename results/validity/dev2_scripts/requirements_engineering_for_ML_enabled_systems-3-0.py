import pandas as pd
d=pd.read_csv('data/requirements_engineering_for_ML-enabled_systems.csv')
c=[x for x in d.columns if x.startswith('Q9') and 'Free' not in x]
for x in c:
    print(x,d[x].value_counts(dropna=False).to_dict())
