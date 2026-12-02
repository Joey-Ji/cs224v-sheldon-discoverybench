import pandas as pd
c=pd.read_csv('data/capital.csv',dtype=str).drop(columns=['group','color'],errors='ignore')
for x in c.columns: c[x]=pd.to_numeric(c[x].str.replace(',','.'),errors='coerce')
z=[x for x in c.columns if x.startswith('Z')]
c['sum']=c[z].sum(axis=1)
c=c.sort_values('BCE',ascending=False)
g=c.set_index('BCE')[['ZMonument','ZCU_AU','sum']]
print(g.round(2).to_string());print(g.diff().round(2).to_string())
g.to_csv('derived/h1_capital_sums.csv')
t=pd.read_csv('data/time_series_data.csv')
t['cent']=(t.CE//100)*100
m=t.groupby('cent')[['MonumentCount_inter','CopperGold_inter']].mean()
print(m.round(2).join(m.diff().round(2),rsuffix='_d').to_string())
