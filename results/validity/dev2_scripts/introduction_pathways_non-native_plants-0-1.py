import pandas as pd
d=pd.read_csv('data/temporal_trends_contingency_table.csv',sep='\t')
p=d.pivot(index='introduction.period',columns='pathway',values='n')
print(p); print(p.idxmax(axis=1)); print(p.sum()); print(p.div(p.sum(axis=1),axis=0).round(2))
