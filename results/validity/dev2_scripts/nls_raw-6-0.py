import pandas as pd,numpy as np,statsmodels.formula.api as smf
d=pd.read_csv('data/nls_raw.csv')
d.columns=['id','age79','occ','mom','dad','hg79','samp','race','sex','fam','inc79']+list(d.columns[11:])
print(d.hg79.describe(), d.age79.describe())
for c in ['mom','dad','hg79','inc79']: d[c]=pd.to_numeric(d[c],errors='coerce').where(lambda s:s>=0)
d['black']=(d.race==1).astype(int)
d['ba']=(d.hg79>=16).astype(int)
print(d.ba.mean(), d.groupby('black').ba.mean())
d['ses']=(d.mom.sub(d.mom.mean())/d.mom.std()+d.dad.sub(d.dad.mean())/d.dad.std()+np.log1p(d.inc79).sub(np.log1p(d.inc79).mean())/np.log1p(d.inc79).std())/3
for f in ['ba~ses*black+age79+sex','ba~ses*black']:
    print(smf.logit(f,d.dropna(subset=['ses','age79','sex'])).fit(disp=0).summary().tables[1])
