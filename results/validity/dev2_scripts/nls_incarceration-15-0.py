import pandas as pd, numpy as np
d=pd.read_csv('data/nls_incarceration_processed.csv')
def g(x):
    x=np.sort(np.asarray(x,float));n=len(x);i=np.arange(1,n+1)
    return (2*(i*x).sum()/(n*x.sum()))-(n+1)/n
print(d.describe())
for neg in ['raw','clip0']:
  for s in ['female','male']:
    for y in [1990,1996]:
        v=d[(d.race=='white')&(d.sex==s)]['composite_wealth_%d'%y].dropna()
        if neg=='clip0': v=v.clip(lower=0)
        print(neg,s,y,len(v),g(v))
