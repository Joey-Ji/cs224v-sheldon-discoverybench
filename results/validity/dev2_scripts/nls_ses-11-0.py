import pandas as pd
from scipy import stats
import statsmodels.formula.api as smf
d=pd.read_csv('data/nls_ses_processed.csv')
d.columns=[c.strip() for c in d.columns]
print(d.groupby('SAMPLE_SEX')['BA DEGREE COMPLETED'].agg(['mean','count']))
t=pd.crosstab(d['SAMPLE_SEX'],d['BA DEGREE COMPLETED']);print(stats.chi2_contingency(t)[1])
d['ba']=d['BA DEGREE COMPLETED'].astype(int);d['sex']=d['SAMPLE_SEX']
print(smf.logit('ba~C(sex)+Q("ABILITY: COMPOSITE OF ASVAB SCORE")+SES+Q("PERCENTILE IN CLASS")+C(SAMPLE_RACE)',d).fit(disp=0).summary().tables[1])
