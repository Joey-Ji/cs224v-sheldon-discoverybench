import pandas as pd
d=pd.read_csv('data/nls_incarceration_processed.csv') if __import__('os').path.exists('data/nls_incarceration_processed.csv') else None
print(d.shape, d.ever_jailed.value_counts())
j=d[d.ever_jailed==1]
for y in [1985,1990,1996]:
    c=f'composite_wealth_{y}'
    m=j.groupby('sex')[c].median(); print(y,m.to_dict(),m.diff().iloc[-1], (j.groupby('sex')[c].mean()).to_dict())
