import pandas as pd,numpy as np
d=pd.read_csv('data/requirements_engineering_for_ML-enabled_systems.csv')
rng=np.random.default_rng(0)
for r in ['Project_Lead','Business_Analyst','Requirement_Engineer','Solution_Architect','Data_Scientist','Developer','Tester']:
    c='Q8_ML_Addressing_'+r
    s=d[c]
    print(r,s.value_counts(dropna=False).to_dict())
    x=s.notna()&(s.astype(str).str.strip()!='')
    x=x.astype(int).values
    b=[rng.choice(x,len(x)).mean() for _ in range(2000)]
    print(' nonnull prop',x.mean(),np.percentile(b,[2.5,97.5]))
print('--- valid only (excl -77)')
v=d[d['Q8_ML_Addressing_Project_Lead']!='-77']
for r in ['Project_Lead','Business_Analyst','Data_Scientist','Developer']:
    x=(v['Q8_ML_Addressing_'+r]=='quoted').astype(int).values
    b=[rng.choice(x,len(x)).mean() for _ in range(5000)]
    print(r,round(x.mean()*100,2),np.percentile(b,[2.5,97.5])*100)
