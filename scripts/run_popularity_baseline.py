#!/usr/bin/env python3
"""Correct type-matched popularity baseline for COLD-AUDIT."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parents[1]
def rank_of(target,base):
    greater=int((base>target).sum()); equal=int((base==target).sum()); return greater+1.0+equal/2.0
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--split',default='splits/v1.1/disease_heldout/assignments.csv')
    ap.add_argument('--assoc',default='data/processed/v1.1/associations_mesh_main_v1.csv')
    ap.add_argument('--repeat',default='0'); ap.add_argument('--fold','--fold',dest='fold',default='0'); ap.add_argument('--out',required=True); args=ap.parse_args()
    assoc=pd.read_csv(ROOT/args.assoc,dtype=str,keep_default_na=False)[['ncrna_id','ncrna_type','disease_id']].drop_duplicates()
    s=pd.read_csv(ROOT/args.split,dtype=str,keep_default_na=False); s=s[(s.repeat==args.repeat)&(s.fold==args.fold)]
    train=s[s.partition=='train']; test=s[s.partition=='test']
    degree=train.groupby('ncrna_id').size().to_dict(); universe={t:sorted(g.ncrna_id.unique()) for t,g in assoc.groupby('ncrna_type')}
    known={(d,t):set(g.ncrna_id) for (d,t),g in assoc.groupby(['disease_id','ncrna_type'])}
    per={}
    for disease,group in test.groupby('disease_id'):
        vals=[]
        for t,tg in group.groupby('ncrna_type'):
            cand=[n for n in universe[t] if n not in known.get((disease,t),set())]
            base=np.array([degree.get(n,0) for n in cand],float)
            for r in tg.itertuples():
                vals.append(1.0/rank_of(degree.get(r.ncrna_id,0),base))
        per[disease]=float(np.mean(vals)) if vals else None
    vals=[v for v in per.values() if v is not None]
    out={'split':args.split,'repeat':args.repeat,'fold':args.fold,'model':'type_matched_popularity','test_pairs':int(len(test)),'test_diseases':int(len(per)),'macro_mrr':float(np.mean(vals)) if vals else None,'coverage':1.0,'per_disease':{str(k):v for k,v in per.items() if v is not None}}
    Path(ROOT/args.out).write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out,indent=2))
if __name__=='__main__': main()
