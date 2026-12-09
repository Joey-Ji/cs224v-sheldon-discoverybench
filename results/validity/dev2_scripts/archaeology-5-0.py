import pandas as pd
d=pd.read_csv('data/capital.csv',decimal=',')
x=d[(d.BCE<=2100)&(d.BCE>=1300)][['BCE','ZAxtSchwert','ZDolch']]
print(x.to_string())
