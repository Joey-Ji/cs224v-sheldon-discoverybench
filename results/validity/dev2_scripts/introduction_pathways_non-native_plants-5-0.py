import pandas as pd, numpy as np, statsmodels.api as sm
d=pd.read_csv('data/invaded_niche_pathways.csv',sep='\t')
d=d[d['n.total']>0]
for sc in ['50m','500m','1000m']:
  for y in ['1956','1993','2009']:
    c=f'urban.{y}.{sc}'
    X=sm.add_constant(d[[c]])
    out=[]
    for p in ['gard','unint','agfo']:
        m=sm.GLM(np.column_stack([d['n.'+p],d['n.total']-d['n.'+p]]),X,family=sm.families.Binomial()).fit()
        out.append(f"{p}:{m.params[c]:.2f}(p={m.pvalues[c]:.3f})")
    print(sc,y,*out)
print(d[['n.gard','n.unint','n.agfo']].sum())
