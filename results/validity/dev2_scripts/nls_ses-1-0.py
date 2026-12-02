import pandas as pd, statsmodels.formula.api as smf
d=pd.read_csv('data/nls_ses_processed.csv').iloc[:,1:];d.columns=['id','race','sex','fam','abil','ba','pct','ses']
d['ba']=d.ba.astype(int)
print(d.groupby('fam').ba.agg(['mean','count']))
print(d[['fam','ba']].corr())
print(smf.logit('ba~fam',d).fit(disp=0).summary().tables[1])
print(smf.logit('ba~fam+ses+abil+pct+C(race)+C(sex)',d).fit(disp=0).summary().tables[1])
