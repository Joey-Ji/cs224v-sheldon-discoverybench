import pandas as pd, numpy as np, statsmodels.api as sm, statsmodels.formula.api as smf
d=pd.read_csv('data/invaded_niche_pathways.csv',sep='\t')
d=d[d['n.total']>0].copy()
d['u']=d['urban.2009.500m'];d['c']=d['cropland.2009.500m'];d['e']=d['elevation']/1000
d['t']=d['annual.temperature'];d['r']=d['annual.rainfall']/1000
for z in ['u','c','e','t','r']: d[z]=(d[z]-d[z].mean())/d[z].std()
def fit(f):
    m=smf.glm(f,d,family=sm.families.Binomial(),data=d,freq_weights=None) if False else smf.glm(f,d,family=sm.families.Binomial())
    return m
d['y']=d['n.gard']/d['n.total']
for f in ['y~u*e+c','y~u*c*e','y~u*e*c+t+r']:
    m=smf.glm(f,d,family=sm.families.Binomial(),freq_weights=d['n.total']).fit(scale='X2')
    print(f);print(m.summary().tables[1])
