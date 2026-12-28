from pathlib import Path
import json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
assoc=pd.read_csv(ROOT/'data/processed/v1.1/associations_mesh_main_v1.csv',dtype=str,keep_default_na=False)[['ncrna_id','ncrna_type','disease_id']].drop_duplicates()
universe={t:sorted(g.ncrna_id.unique()) for t,g in assoc.groupby('ncrna_type')}
known={(d,t):set(g.ncrna_id) for (d,t),g in assoc.groupby(['disease_id','ncrna_type'])}
harm=np.cumsum(1.0/np.arange(1,10001))
def H(n): return float(harm[n-1]) if n<=10000 else float(np.log(n)+np.euler_gamma+1/(2*n))
out={}
for s in ['random','family_miRNA','degree_matched','disease_closure','disease_heldout','temporal_2019','doid_cancer_heldout','doid_disease_closure','doid_disease_closure_strict','temporal_2020','temporal_2021']:
 f=ROOT/f'splits/v1.1/{s}/assignments.csv'
 if not f.exists(): continue
 sp=pd.read_csv(f,dtype=str,keep_default_na=False)
 sp=sp[(sp.repeat=='0')&(sp.fold=='0')]
 test=sp[sp.partition=='test']
 per=[]
 for d,group in test.groupby('disease_id'):
  vals=[]
  for t,tg in group.groupby('ncrna_type'):
   N=len(universe[t])-len(known.get((d,t),set()))+1
   vals += [H(N)/N]*len(tg)
  per.append(float(np.mean(vals)) if vals else None)
 per=[v for v in per if v is not None]
 out[s]={'chance_macro_mrr':float(np.mean(per)),'n_diseases':len(per),'test_pairs':int(len(test))}
 print(s,out[s])
(ROOT/'data/processed/v1.1/chance_by_split.json').write_text(json.dumps(out,indent=2))
