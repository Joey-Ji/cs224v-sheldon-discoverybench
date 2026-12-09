import pandas as pd
d=pd.read_csv([f for f in __import__('os').listdir('data') if f.endswith('.csv')][0].join(['data/','']))
print(d['project.x'].value_counts(), d['project.y'].value_counts())
for p,g in d.groupby('project.x'):
    print(p,len(g))
    print(g['us_lab.o'].value_counts(dropna=False,normalize=True))
    print(g['us_lab.r'].value_counts(dropna=False,normalize=True))
    print(g['us_lab.o'].dropna().mean(),g['us_lab.r'].dropna().mean())
