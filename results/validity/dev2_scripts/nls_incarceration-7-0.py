import pandas as pd
d=pd.read_csv('data/nls_incarceration_processed.csv')
c=[x for x in d.columns if 'wealth' in x]
print(d.groupby('race')[c].agg(['mean','median','count']).T)
g=d.groupby('race')[c].mean();print(g.loc['black']-g.loc['hipanic']);print(g.loc['hipanic']/g.loc['black'])
m=d.groupby('race')[c].median();print(m.loc['black']-m.loc['hipanic'])
