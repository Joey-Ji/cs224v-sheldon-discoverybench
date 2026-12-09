import pandas as pd,numpy as np
d=pd.read_csv('data/requirements_engineering_for_ML-enabled_systems.csv')
cols=[c for c in d if c.startswith('Q10') and 'Free' not in c and 'Not_Doc' not in c]
v=d[d['Q10_ML_Documentation_Notebooks']!='-77']
rng=np.random.default_rng(0)
for name,sub in [('valid',v)]:
    p=(sub[cols]=='quoted').mean()*100
    print(p.sort_values(ascending=False))
    x=(sub['Q10_ML_Documentation_Notebooks']=='quoted').values
    b=[rng.choice(x,len(x)).mean()*100 for _ in range(5000)]
    print(len(sub),np.percentile(b,[2.5,97.5]))
