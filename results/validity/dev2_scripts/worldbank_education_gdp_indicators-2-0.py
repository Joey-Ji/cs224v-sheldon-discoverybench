import pandas as pd, numpy as np, statsmodels.api as sm
d='data/'
def ld(f):
    df=pd.read_csv(d+f).set_index('Country Code').drop(columns='Country Group')
    df.columns=[int(c[:4]) for c in df.columns]
    return df.apply(pd.to_numeric,errors='coerce').T
edu=ld('Adjusted_savings_education_expenditure_percentage_of_GNI.csv')
gni=ld('GNI_per_capita_constant_2015_USdollar.csv')
for g in ['SSF','LMC']:
    x=edu[g];y=gni[g];m=x.notna()&y.notna()
    print(g,m.sum(),'edu mean',x.mean(),'gni mean',y.mean())
    r=sm.OLS(y[m],sm.add_constant(x[m])).fit();print(' levels slope',r.params.iloc[1],'R2',r.rsquared,'p',r.pvalues.iloc[1])
    r=sm.OLS(np.log(y[m]),sm.add_constant(x[m])).fit();print(' log slope',r.params.iloc[1],'R2',r.rsquared)
    dx=x.diff();dy=y.pct_change();mm=dx.notna()&dy.notna()
    r=sm.OLS(dy[mm],sm.add_constant(dx[mm])).fit();print(' diff slope',r.params.iloc[1],'p',r.pvalues.iloc[1])
