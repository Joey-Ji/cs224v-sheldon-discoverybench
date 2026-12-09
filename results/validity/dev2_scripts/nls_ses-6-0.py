import pandas as pd, statsmodels.formula.api as smf
d=pd.read_csv('data/nls_ses_processed.csv')
d.columns=['ix','id','race','sex','fam','asvab','ba','pct','ses']
d=d.dropna(); d['ba']=d.ba.astype(int)
d=d[d.race.isin(['Black','White'])].copy()
d['b']=(d.race=='Black').astype(int)
print(d.race.value_counts())
for f in ['ba~ses*b','ba~ses*b+C(sex)+fam+asvab+pct']:
    for m in (smf.logit,smf.ols):
        r=m(f,d).fit(disp=0); print(f,m.__name__,r.params['ses:b'],r.pvalues['ses:b'],r.params['b'])
d['q']=pd.qcut(d.ses,4,labels=False)
print(d.groupby(['q','b']).ba.mean().unstack())
a=pd.read_csv('data/nls_ses_processed.csv');a.columns=d.columns[:0].tolist() or ['ix','id','race','sex','fam','asvab','ba','pct','ses']
a=a.dropna();a['ba']=a.ba.astype(int);a['b']=(a.race=='Black').astype(int)
for f in ['ba~ses*b','ba~ses*b+asvab+pct']:
    r=smf.logit(f,a).fit(disp=0);print('all',f,r.params['ses:b'],r.pvalues['ses:b'])
