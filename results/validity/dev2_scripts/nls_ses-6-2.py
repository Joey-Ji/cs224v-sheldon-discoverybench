import pandas as pd, statsmodels.formula.api as smf
d=pd.read_csv('data/nls_ses_processed.csv')
d.columns=['ix','id','race','sex','fam','asvab','ba','pct','ses']
d['ba']=d.ba.astype(int);d['black']=(d.race=='Black').astype(int);d['hisp']=(d.race=='Hispanic').astype(int)
d['male']=(d.sex=='Male').astype(int)
for f in ['ba~ses*black+hisp+ses:hisp','ba~ses*black+hisp+ses:hisp+male+asvab+pct+fam']:
    for m in (smf.logit,smf.ols):
        r=m(f,d).fit(disp=0);print(f,m.__name__,r.params['ses:black'],r.pvalues['ses:black'])
d2=d[d.race!='Hispanic']
r=smf.logit('ba~ses*black',d2).fit(disp=0);print('BW',r.params['ses:black'],r.pvalues['ses:black'])
for f in ['ba~ses*black+hisp','ba~ses*black+hisp+male+asvab+pct+fam','ba~ses*black+hisp+male+pct','ba~ses*black+hisp+male+asvab']:
    r=smf.logit(f,d).fit(disp=0);print(f,r.params['ses:black'],r.pvalues['ses:black'])
