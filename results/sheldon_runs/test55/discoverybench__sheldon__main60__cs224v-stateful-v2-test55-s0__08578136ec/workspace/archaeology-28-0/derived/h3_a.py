import pandas as pd
d=pd.read_csv('data/capital.csv')
d=d.drop(columns=['group','color'],errors='ignore')
print(d.dtypes.to_string())
d=d.apply(pd.to_numeric,errors='coerce')
cols=[c for c in d.columns if c!='BCE']
d['sum']=d[cols].sum(axis=1,min_count=1)
d['cent']=(d.BCE//100)*100
g=d.groupby('cent')[['ZMonument','ZCU_AU','sum']].mean()
print(g.round(2).to_string())
print(g.diff().round(2).to_string())
