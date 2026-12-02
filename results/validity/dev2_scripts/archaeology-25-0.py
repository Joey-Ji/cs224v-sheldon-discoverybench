import pandas as pd
d=pd.read_csv('data/capital.csv',decimal=',')
s=d[(d.BCE<=3400)&(d.BCE>=3000)][['BCE','Zhausgr','Zamber','ZMonument']]
print(s.to_string())
print(s.corr())
