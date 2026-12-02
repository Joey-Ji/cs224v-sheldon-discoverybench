import pandas as pd
d=pd.read_csv('data/time_series_data.csv')
d=d[(d.CE<=-400)&(d.CE>=-1800)].copy()
d['cent']=(d.CE//100)*100
c=['MonumentCount_inter','CopperGold_inter']
k=['HatchetSword_inter','Dagger_inter','HouseSize_inter','CopperGold_inter','Amber_inter','MonumentCount_inter','Depot_inter','Sickle_inter','AxesCelts_inter','MonumentSize_inter','PotteryForm_inter','PotteryDecoration_inter']
d['sum']=d[k].sum(axis=1)
g=d.groupby('cent')[c+['sum']].mean()
print(pd.concat([g.round(2),g.diff().round(2).add_suffix('_d')],axis=1).to_string())
