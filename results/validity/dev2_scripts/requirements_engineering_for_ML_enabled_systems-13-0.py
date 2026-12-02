import pandas as pd,numpy as np
d=pd.read_csv('data/requirements_engineering_for_ML-enabled_systems.csv')
c=[x for x in d if x.startswith('Q12') and 'Free' not in x and 'Others' not in x]
v=d[d[c[0]]!='-77']
r=np.random.default_rng(0)
for x in c:
    a=(v[x]=='quoted').values
    b=[r.choice(a,len(a)).mean() for _ in range(2000)]
    print(x,a.mean(),np.percentile(b,[2.5,97.5]))
