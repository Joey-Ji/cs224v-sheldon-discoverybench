import pandas as pd
d=pd.read_csv('data/capital.csv',decimal=',')
d=d.drop(columns=['group','color'],errors='ignore')
c=[x for x in d.columns if x!='BCE']
d['sum']=d[c].sum(axis=1)
d['c']=(d.BCE//100)*100
g=d.groupby('c')[['ZMonument','ZCU_AU','sum']].mean()
print(g.round(2).to_string())
print(g.diff().round(2).to_string())
