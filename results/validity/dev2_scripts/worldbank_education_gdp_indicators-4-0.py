import pandas as pd,numpy as np,glob
from scipy.stats import pearsonr
d={}
for f in glob.glob('data/*.csv'):
    df=pd.read_csv(f).set_index('Country Code').iloc[:,1:].apply(pd.to_numeric,errors='coerce')
    df.columns=[int(c[:4]) for c in df.columns]; d[f.split('/')[-1][:12]]=df
ex=d['Exports_of_g']; gni=d['GNI_per_capi']; lf=d['Labor_force_']
for g in ex.index:
    for name,x in [('gni',gni),('lfpr',lf),('prim',d['School_enrol'] if False else None)]:
        if x is None: continue
        s=pd.concat([x.loc[g],ex.loc[g]],axis=1).dropna()
        print(g,name,len(s),pearsonr(s.iloc[:,0],s.iloc[:,1]))
        s2=pd.concat([x.loc[g].pct_change(),ex.loc[g]],axis=1).dropna()
        if len(s2)>3: print(' growth',pearsonr(s2.iloc[:,0],s2.iloc[:,1]))
