import pandas as pd
c=pd.read_csv('data/capital.csv',decimal=',')
print(c[['BCE','Zhausgr']].to_string())
t=pd.read_csv('data/time_series_data.csv')
h=t[['CE','HouseSize']].dropna()
h['d']=h.HouseSize.diff()
print(h[h.d!=0].head(15))
