import pandas as pd
d=pd.read_csv([f for f in __import__('os').listdir('data') if f.endswith('.csv')][0].join(['data/','']))
d['p']=d['project.x']
for p,g in d.groupby('p'):
    print(p,len(g))
    for s in 'or':
        print(s,g['compensation.'+s].value_counts(normalize=True,dropna=False).round(3).to_dict())
