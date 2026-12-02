import pandas as pd,statsmodels.formula.api as smf
d=pd.read_csv('data/nls_ses_processed.csv')
d.columns=['ix','id','race','sex','fam','asvab','ba','pct','ses']
d['ba']=d.ba.astype(int)
print(d.groupby('race').ses.describe())
for r,g in d.groupby('race'):
    print(r,g.ses.corr(g.ba),g.ses.corr(g.pct),g.ses.corr(g.asvab))
    m=smf.logit('ba~ses',g).fit(disp=0);print(' logit',m.params['ses'],m.pvalues['ses'])
    m=smf.ols('ba~ses+asvab+pct+sex',g).fit();print(' ols',m.params['ses'])
