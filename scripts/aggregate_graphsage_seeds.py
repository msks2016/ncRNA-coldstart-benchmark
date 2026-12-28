import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
splits=['random','family_miRNA','degree_matched','disease_closure','disease_heldout','temporal_2019']
out=ROOT/'data/processed/v1.1/graphsage_3seed.json'
res={}
for s in splits:
    files=[]
    for seed in ['20261112','20261113','20261114']:
        if s=='disease_heldout' and seed=='20261112':
            f=ROOT/'data/processed/v1.1/r_graphsage_disease_heldout.csv'
        elif seed=='20261112':
            f=ROOT/f'data/processed/v1.1/r_graphsage_{s}_seed{seed}.csv'
        elif s=='disease_heldout':
            f=ROOT/f'data/processed/v1.1/r_graphsage_disease_heldout_seed{seed}.csv'
        else:
            f=ROOT/f'data/processed/v1.1/r_graphsage_{s}_fold0_seed{seed}.csv'
        if not f.exists():
            print('MISSING',f); continue
        import pandas as pd
        d=pd.read_csv(f); res.setdefault(s,[]).append((float(d.test_mrr.iloc[0]),float(d.test_pop.iloc[0])))
    if s in res and len(res[s])==3:
        m=np.mean([x[0] for x in res[s]]); sd=np.std([x[0] for x in res[s]],ddof=1); p=np.mean([x[1] for x in res[s]])
        print(s,f'{m:.5f} ± {sd:.5f} vs {p:.5f}')
out.write_text(json.dumps(res,indent=2))
print('wrote',out)
