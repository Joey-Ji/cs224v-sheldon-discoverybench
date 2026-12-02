import pandas as pd
d=pd.read_csv('data/time_series_data.csv')
d=d[(d.CE<=-1000)&(d.CE>=-2500)].copy()
d['c']=(d.CE//100)*100
g=d.groupby('c')[['MonumentCount_inter','CopperGold_inter']].mean()
g['sum2']=g.sum(axis=1)
print(g.round(2).to_string());print(g.diff().round(2).to_string())
