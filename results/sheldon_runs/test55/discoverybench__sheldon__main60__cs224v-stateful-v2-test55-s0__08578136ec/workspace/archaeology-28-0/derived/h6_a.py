import pandas as pd
d=pd.read_csv('data/time_series_data.csv')
d=d[(d.CE<=-600)&(d.CE>=-1400)].copy()
k=['HatchetSword_inter','Dagger_inter','HouseSize_inter','CopperGold_inter','Amber_inter','MonumentCount_inter','Depot_inter','Sickle_inter','AxesCelts_inter','MonumentSize_inter','PotteryForm_inter','PotteryDecoration_inter']
d['sum']=d[k].sum(axis=1)
for w,name in[(100,'cent'),(50,'half')]:
    d[name]=(d.CE//w)*w
    g=d.groupby(name)[['MonumentCount','MonumentCount_inter','CopperGold','CopperGold_inter','sum','g_all_mean']].mean()
    print(pd.concat([g.round(2),g[['MonumentCount_inter','CopperGold_inter','sum']].diff().round(2).add_suffix('_d')],axis=1).to_string())
c=pd.read_csv('derived/h3_capital_sum.csv')
c=c[(c.BCE<=1400)&(c.BCE>=600)].copy()
c['cent']=c.BCE//100*100
print(c.groupby('cent')[['ZMonument','ZCU_AU','sum']].mean().round(2).sort_index(ascending=False))
