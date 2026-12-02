import pandas as pd, numpy as np, statsmodels.api as sm
d=pd.read_csv('data/invaded_niche_pathways.csv',sep=None,engine='python')
print(d.shape)
for u in ['urban.2009.50m','urban.2009.500m','urban.2009.1000m']:
    print(u,[round(d[u].corr(d[c],method='spearman'),3) for c in ['n.gard','n.unint','n.agfo','n.total']])
X=d[['urban.2009.500m','cropland.2009.500m','elevation']].copy();X=(X-X.mean())/X.std();X=sm.add_constant(X)
for c in ['n.gard','n.unint','n.agfo']:
    r=sm.GLM(d[c],X,family=sm.families.Poisson()).fit();print(c,r.params.round(3).to_dict(),r.pvalues.round(4).to_dict())
d['pg']=d['n.gard']/d['n.total'];d['pu']=d['n.unint']/d['n.total']
print(d[['pg','pu']].corrwith(d['urban.2009.500m']))
