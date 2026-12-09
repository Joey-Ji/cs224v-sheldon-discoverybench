import pandas as pd,numpy as np
d=pd.read_csv('data/requirements_engineering_for_ML-enabled_systems.csv')
c=d['Q11_ML_NFRs_Not_Considered']
print(c.value_counts(dropna=False),len(d))
for name,s in [('all',c)]:
    pass
rng=np.random.default_rng(0)
for lab,base in [('all',c),('nonnull',c.dropna())]:
    for tgt in ['Not at all','Not considered at all']:
        pass
print(c.unique())
print(d['Q11_ML_NFRs_Data_Quality'].value_counts())
for base in [c,c[c!='-77']]:
    x=(base=='quoted').values.astype(float)
    b=[rng.choice(x,len(x)).mean() for _ in range(2000)]
    print(x.mean(),np.percentile(b,[2.5,97.5]))
