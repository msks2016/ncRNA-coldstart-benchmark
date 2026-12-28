import json
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
splits=['random','family_miRNA','degree_matched','disease_closure','disease_heldout','temporal_2019']
types=['miRNA','lncRNA','circRNA']
seeds=['20261112','20261113','20261114']
# GraphSAGE runs per split
out={}
for s in splits:
    runs=[]
    folds=['0'] if s not in ['disease_heldout','family_miRNA'] else ['0','1','2','3','4']
    for fold in folds:
        for seed in seeds:
            if fold=='0':
                if s=='disease_heldout' and seed=='20261112':
                    f=ROOT/'data/processed/v1.1/r_graphsage_disease_heldout.csv'
                elif seed=='20261112':
                    f=ROOT/f'data/processed/v1.1/r_graphsage_{s}_seed{seed}.csv'
                elif s=='disease_heldout':
                    f=ROOT/f'data/processed/v1.1/r_graphsage_disease_heldout_seed{seed}.csv'
                else:
                    f=ROOT/f'data/processed/v1.1/r_graphsage_{s}_fold0_seed{seed}.csv'
            else:
                f=ROOT/f'data/processed/v1.1/r_graphsage_{s}_fold{fold}_seed{seed}.csv'
            if f.exists():
                d=pd.read_csv(f); runs.append(float(d.test_mrr.iloc[0]))
    if runs:
        out[s]={'graphsage_mean':round(float(np.mean(runs)),5),'graphsage_sd':round(float(np.std(runs,ddof=1)),5),'n_runs':len(runs)}
        print('GS',s,out[s])
# Content runs per split
for s in splits:
    runs=[]
    folds=['0'] if s not in ['disease_heldout','family_miRNA'] else ['0','1','2','3','4']
    for fold in folds:
        reps=['0','1','2'] if fold=='0' else ['0']
        for rep in reps:
            per={}
            for t in types:
                if fold=='0':
                    f=ROOT/f'data/processed/v1.1/content_{t}_{s}.json' if rep=='0' else ROOT/f'data/processed/v1.1/content_{t}_{s}_rep{rep}.json'
                else:
                    f=ROOT/f'data/processed/v1.1/content_{t}_{s}_fold{fold}.json'
                if not f.exists(): continue
                d=json.load(open(f))
                if d.get('empty'): continue
                for k,v in d.get('per_disease_content',{}).items(): per.setdefault(k,[]).append(v)
            if per:
                runs.append(float(np.mean([np.mean(v) for v in per.values()])))
    if runs:
        out.setdefault(s,{}).update({'content_mean':round(float(np.mean(runs)),5),'content_sd':round(float(np.std(runs,ddof=1)),5),'content_runs':len(runs)})
        print('CT',s,out[s].get('content_mean'),out[s].get('content_sd'),out[s].get('content_runs'))
(ROOT/'data/processed/v1.1/final_grid.json').write_text(json.dumps(out,indent=2))
print('wrote final_grid.json')
