import pandas as pd
d=pd.read_csv('data/capital.csv',decimal=',').drop(columns=['group','color'],errors='ignore')
cols=[c for c in d.columns if c!='BCE']
d[cols]=d[cols].apply(pd.to_numeric,errors='coerce')
d['sum']=d[cols].sum(axis=1)
d=d[(d.BCE<=4000)&(d.BCE>=0)]
d['cent']=(d.BCE//100)*100
g=d.groupby('cent')[['ZMonument','ZCU_AU','sum']].mean().sort_index(ascending=False)
df=g.diff()
z=df/df.std()
print(pd.concat([g.round(2),df.round(2),(z<-1)],axis=1).to_string())
print('ALL3',list(z.index[(z<-1).all(axis=1)]))
print('SD',df.std().round(3).to_dict())
z.to_csv('derived/h7_z.csv')
