import pandas as pd, statsmodels.formula.api as smf
d=pd.read_csv('data/nls_incarceration_processed.csv')
print(d.describe())
b=d[d.race=='black'].dropna()
print(len(b), b.ever_jailed.mean())
for y in ['1985','1990','1996']:
    c='composite_wealth_'+y
    b['q']=pd.qcut(b['composite_wealth_1985'],4,labels=False,duplicates='drop')
    print(y,b.groupby(['q','ever_jailed'])[c].mean().unstack())
    print(smf.ols(f'{c}~ever_jailed*composite_wealth_1985',b).fit().summary().tables[1])
    for q in [0.25,0.5,0.75,0.9]:
        r=smf.quantreg(f'{c}~ever_jailed',b).fit(q=q); print(q,r.params['ever_jailed'])
