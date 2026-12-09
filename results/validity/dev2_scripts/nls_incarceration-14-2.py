import pandas as pd
d=pd.read_csv('data/nls_incarceration_processed.csv')
print(d.shape, d.isna().sum().to_dict())
for f in [d, d.dropna(subset=['composite_wealth_1985','composite_wealth_1990'])]:
    g=f.groupby(['race','sex'])[['composite_wealth_1985','composite_wealth_1990']].median()
    g['pct']=(g.iloc[:,1]-g.iloc[:,0])/g.iloc[:,0]*100
    print(g)
g=d.groupby(['race','sex'])[['composite_wealth_1985','composite_wealth_1990']].mean()
g['pct']=(g.iloc[:,1]-g.iloc[:,0])/g.iloc[:,0]*100
print(g)
