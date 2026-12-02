import pandas as pd;pd.set_option("display.width",250);pd.set_option("display.max_columns",20)
d=pd.read_csv([f for f in __import__('os').listdir('data') if f.endswith('.csv')][0].join(['data/','']))
print(d['project.x'].value_counts(), d['project.y'].value_counts())
for p,g in d.groupby('project.x'):
    print(p,len(g),g[['author_citations_avg.o','author_citations_avg.r','author_citations_max.o','author_citations_max.r']].agg(['mean','max','count']))
