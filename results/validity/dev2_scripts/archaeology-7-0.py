import pandas as pd
d=pd.read_csv('data/capital.csv',decimal=',')
print(d[['BCE','ZCU_AU']].to_string())
t=pd.read_csv('data/time_series_data.csv')
s=t[['CE','CopperGold']].dropna()
print(s.to_string())
from scipy.signal import find_peaks
print(d.BCE.values[find_peaks(d.ZCU_AU.values)[0]])
