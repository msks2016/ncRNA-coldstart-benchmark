import json,glob,numpy as np,pandas as pd
from pathlib import Path
R=Path('data/processed/v1.1')
seeds=['20261112','20261113','20261114']; types=['miRNA','lncRNA','circRNA']
# Content: combine per-type per disease per run
specs={'random':['0'], 'family_miRNA':['0','1','2','3','4'], 'degree_matched':['0'], 'disease_closure':['0'], 'disease_heldout':['0','1','2','3','4'], 'temporal_2019':['0']}
for s,folds in specs.items():
 contents=[]; pops=[]; per_content={}; per_pop={}
 for fold in folds:
  reps=['0','1','2'] if fold=='0' else ['0']
  for rep in reps:
   c={}; p={}
   for t in types:
    if fold=='0':
     f=R/f'content_{t}_{s}.json' if rep=='0' else R/f'content_{t}_{s}_rep{rep}.json'
    else: f=R/f'content_{t}_{s}_fold{fold}.json'
    if not f.exists(): continue
    d=json.load(open(f))
    if d.get('empty'): continue
    for k,v in d.get('per_disease_content',{}).items(): c.setdefault(k,[]).append(v)
    for k,v in d.get('per_disease_popularity',{}).items(): p.setdefault(k,[]).append(v)
   if c:
    content={k:float(np.mean(v)) for k,v in c.items()}; pop={k:float(np.mean(v)) for k,v in p.items()}
    contents.append(np.mean(list(content.values()))); pops.append(np.mean(list(pop.values())))
    for k,v in content.items(): per_content.setdefault(k,[]).append(v)
    for k,v in pop.items(): per_pop.setdefault(k,[]).append(v)
 print(s,'runs',len(contents),'content',round(float(np.mean(contents)),5),'sd',round(float(np.std(contents,ddof=1)),5) if len(contents)>1 else None,'pop',round(float(np.mean(pops)),5),'pop_sd',round(float(np.std(pops,ddof=1)),5) if len(pops)>1 else None)
 if s=='random':
  a={k:np.mean(v) for k,v in per_content.items()}; b={k:np.mean(v) for k,v in per_pop.items()}; keys=set(a)&set(b); dif=np.array([a[k]-b[k] for k in keys]); rng=np.random.default_rng(20261112); boot=[rng.choice(dif,len(dif),replace=True).mean() for _ in range(1000)]
  print('RANDOM_CI',dif.mean(),np.percentile(boot,[2.5,97.5]),len(dif))
# GraphSAGE family pop
files=[R/f'r_graphsage_family_miRNA_fold{f}_seed{sd}.csv' for f in range(5) for sd in seeds]
vals=[]
for f in files:
 if f.exists():
  d=pd.read_csv(f); vals.append(float(d.test_pop.iloc[0]))
print('family GS pop n',len(vals),'mean',np.mean(vals),'sd',np.std(vals,ddof=1))
