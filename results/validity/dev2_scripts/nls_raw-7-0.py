import pandas as pd, numpy as np, statsmodels.api as sm
d=pd.read_csv('data/nls_raw.csv')
g=d['Highest grade completed, 1979']; g=g.where(g<=20)
m=d["Highest grade completed by respondent's mother, 1979"]; f=d["Highest grade completed by respondent's father, 1979"]
inc=np.log1p(d['Total net family income, previous calendar year, 1979'])
z=lambda s:(s-s.mean())/s.std()
d['ses']=pd.concat([z(m),z(f),z(inc)],axis=1).mean(axis=1,skipna=False)
d['ba']=(g>=16).astype(float).where(g.notna())
print(d.ba.sum())
for name,X in [('ses',d[['ses']]),('ses+age',pd.concat([d['ses'],d['Age of respondent, 1979']],axis=1))]:
    x=pd.concat([X,d.ba],axis=1).dropna()
    r=sm.Logit(x.ba,sm.add_constant(x.drop(columns='ba'))).fit(disp=0)
    print(name,len(x),r.params.to_dict(),r.pvalues.to_dict())
# alt: ba among age>=20
x=d[d['Age of respondent, 1979']>=21][['ses','ba']].dropna()
r=sm.Logit(x.ba,sm.add_constant(x[['ses']])).fit(disp=0);print('age21+',len(x),r.params.to_dict(),x.ba.sum())
