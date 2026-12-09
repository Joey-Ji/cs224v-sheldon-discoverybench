import pandas as pd, numpy as np, statsmodels.formula.api as smf, statsmodels.api as sm
d=pd.read_csv('data/invasion_success_pathways.csv')
d['lm']=np.log(d.mrt)
for y in ['number.of.invaded.plots','area.of.occupancy.10km','habitat.range','invaded.niche.breadth']:
    d['y']=np.log(d[y]) if y!='invaded.niche.breadth' else d[y]
    m=smf.ols('y~lm*C(Q("intro.pathway"))',d).fit()
    print(y);print(m.params.round(3));print(sm.stats.anova_lm(m,typ=2).round(3))
    for p,g in d.groupby('intro.pathway'):
        print(p,len(g),np.polyfit(g.lm,g.y,1)[0].round(3))
