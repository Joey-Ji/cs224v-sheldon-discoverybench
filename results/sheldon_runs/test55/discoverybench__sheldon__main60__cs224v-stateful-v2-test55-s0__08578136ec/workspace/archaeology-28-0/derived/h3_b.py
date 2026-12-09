import pandas as pd
d=pd.read_csv('data/capital.csv',decimal=',')
d=d.drop(columns=['group','color'],errors='ignore')
cols=[c for c in d.columns if c!='BCE']
d[cols]=d[cols].apply(pd.to_numeric,errors='coerce')
d['sum']=d[cols].sum(axis=1)
d['cent']=(d.BCE//100)*100
g=d.groupby('cent')[['ZMonument','ZCU_AU','sum']].mean()
print(pd.concat([g.round(2),g.diff().round(2).add_suffix('_d')],axis=1).sort_index(ascending=False).to_string())
d.to_csv('derived/h3_capital_sum.csv',index=False)
