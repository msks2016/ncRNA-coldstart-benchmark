import json, numpy as np, pandas as pd
from pathlib import Path
R=Path('data/processed/v1.1')
def load(f): return json.load(open(R/f))
def combo(files):
 per={}
 for f in files:
  d=load(f)
  for k,v in d.get('per_disease',{}).items(): per.setdefault(k,[]).append(v)
 return {k:float(np.mean(v)) for k,v in per.items()}
def mean_ci(a,b,seed=20261112):
 keys=sorted(set(a)&set(b)); dif=np.array([a[k]-b[k] for k in keys])
 rng=np.random.default_rng(seed); boot=[rng.choice(dif,len(dif),replace=True).mean() for _ in range(1000)]
 return float(dif.mean()),float(np.percentile(boot,2.5)),float(np.percentile(boot,97.5)),len(dif)
# disease LP/NCP
pop_dh=load('pop_disease_heldout.json')['per_disease']; lp=load('lp_disease_heldout.json')['per_disease']
ncp=combo(['ncp_miRNA_disease_heldout.json','ncp_lncRNA_disease_heldout.json','ncp_circRNA_disease_heldout.json'])
print('LP-pop',mean_ci(lp,pop_dh)); print('NCP-pop',mean_ci(ncp,pop_dh))
# temporal content and graphsage
pop_t=load('pop_temporal_2019.json')['per_disease']
content=combo(['content_miRNA_temporal_2019.json','content_lncRNA_temporal_2019.json','content_circRNA_temporal_2019.json'])
print('content-pop temporal',mean_ci(content,pop_t))
gs=[]
for f in ['graphsage_per_disease_temporal_2019_seed20261112.csv','graphsage_per_disease_temporal_2019_fold0_seed20261113.csv','graphsage_per_disease_temporal_2019_fold0_seed20261114.csv']:
 if (R/f).exists(): gs.append(pd.read_csv(R/f).set_index('disease'))
print('gs files',len(gs))
if gs:
 per={}
 for d in set(gs[0].index):
  try: per[str(d)]=float(np.mean([x.loc[d,'graphsage'] for x in gs]))
  except: pass
 print('GS-pop temporal',mean_ci(per,pop_t))
