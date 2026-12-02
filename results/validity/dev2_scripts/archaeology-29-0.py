import pandas as pd
d=pd.read_csv('data/time_series_data.csv')
m=d.MonumentCount_inter
print(d.loc[m.idxmax(),['CE','MonumentCount_inter']])
pk=d.CE[m.idxmax()]
for c in ['MonumentCount','PotteryForm_inter','PotteryDecoration_inter']:
    s=d.set_index('CE')[c]
    print(c, s.loc[pk-300:pk+300:50].round(2).tolist())
c=pd.read_csv('data/capital.csv',decimal=',')
print(c[['BCE','ZMonument','ZKeform','Zkeverz']].iloc[::2].to_string())
