import json,numpy as np,pandas as pd
from pathlib import Path
R=Path('data/processed/v1.1')
pop=json.load(open(R/'pop_temporal_2019.json'))['per_disease']
per={}
for f in ['content_miRNA_temporal_2019.json','content_lncRNA_temporal_2019.json','content_circRNA_temporal_2019.json']:
 d=json.load(open(R/f))
 for k,v in d.get('per_disease_content',{}).items(): per.setdefault(k,[]).append(v)
content={k:float(np.mean(v)) for k,v in per.items()}
keys=sorted(set(content)&set(pop)); dif=np.array([content[k]-pop[k] for k in keys]); rng=np.random.default_rng(20261112); boot=[rng.choice(dif,len(dif),replace=True).mean() for _ in range(1000)]
print('content-pop temporal',dif.mean(),np.percentile(boot,[2.5,97.5]),len(dif))
# graphsage 3 seeds per disease
frames=[]
for f in ['graphsage_per_disease_temporal_2019_seed20261112.csv','graphsage_per_disease_temporal_2019_seed20261113.csv','graphsage_per_disease_temporal_2019_seed20261114.csv']:
 if (R/f).exists(): frames.append(pd.read_csv(R/f).set_index('disease'))
print('gs frames',len(frames))
if frames:
 common=set(frames[0].index)
 for x in frames[1:]: common &= set(x.index)
 dif=[]
 for d in common:
  dif.append(float(np.mean([x.loc[d,'graphsage']-x.loc[d,'popularity'] for x in frames])))
 dif=np.array(dif); boot=[rng.choice(dif,len(dif),replace=True).mean() for _ in range(1000)]
 print('gs-pop temporal',dif.mean(),np.percentile(boot,[2.5,97.5]),len(dif))
