import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
splits=['random','family_miRNA','degree_matched','disease_closure','disease_heldout','temporal_2019']
types=['miRNA','lncRNA','circRNA']
res={}
for s in splits:
    per={}; pop={}
    for t in types:
        f=ROOT/f'data/processed/v1.1/content_{t}_{s}.json'
        if not f.exists(): print('MISSING',f); continue
        d=json.load(open(f))
        for k,v in d.get('per_disease_content',{}).items(): per.setdefault(k,[]).append(v)
        for k,v in d.get('per_disease_popularity',{}).items(): pop.setdefault(k,[]).append(v)
    if per:
        m=np.mean([np.mean(v) for v in per.values()])
        p=np.mean([np.mean(v) for v in pop.values()]) if pop else None
        res[s]={'content_macro':float(m),'popularity_macro':float(p) if p is not None else None,'n_diseases':len(per)}
        print(s,round(m,5),round(p,5) if p is not None else None)
(ROOT/'data/processed/v1.1/content_type_macro.json').write_text(json.dumps(res,indent=2))
