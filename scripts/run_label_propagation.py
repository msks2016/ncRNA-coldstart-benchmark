#!/usr/bin/env python3
"""Published similarity label-propagation baseline for COLD-AUDIT.

Scores a test pair (d, n) as the similarity-weighted average of training
associations of n across diseases similar to d. Similarity uses only disease
ontology/name metadata, never labels or test edges. This is a one-step
label-propagation / network-consistency baseline and can score a disease with
no training associations through similarity to known diseases.
"""
from __future__ import annotations
import argparse, json, math, re
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

ROOT=Path(__file__).resolve().parents[1]
STOP={'of','the','and','with','disease','diseases','syndrome','disorder','disorders','neoplasm','neoplasms'}

def tokens(text):
    return {t for t in re.findall(r'[a-z0-9]+',str(text).lower()) if len(t)>2 and t not in STOP}
def ancestors(field):
    out=set()
    for tree in str(field).split(';'):
        tree=tree.strip()
        if not tree: continue
        parts=tree.split('.')
        for i in range(1,len(parts)+1): out.add('.'.join(parts[:i]))
    return out
def jac(a,b):
    if not a or not b: return 0.0
    return len(a&b)/len(a|b)
def rank_of(target, base):
    greater=int((base>target).sum()); equal=int((base==target).sum())
    return greater+1.0+equal/2.0

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--split',default='splits/v1.1/disease_heldout/assignments.csv')
    ap.add_argument('--assoc',default='data/processed/v1.1/associations_mesh_main_v1.csv')
    ap.add_argument('--entities',default='data/processed/v1.1/entities_mesh_main_v1.csv')
    ap.add_argument('--similarity-field',default='mesh_tree')
    ap.add_argument('--repeat',default='0'); ap.add_argument('--fold',default='0')
    ap.add_argument('--name-weight',type=float,default=0.3)
    ap.add_argument('--out',required=True)
    args=ap.parse_args()
    assoc=pd.read_csv(ROOT/args.assoc,dtype=str,keep_default_na=False)
    assoc=assoc[['ncrna_id','ncrna_type','disease_id']].drop_duplicates()
    entities=pd.read_csv(ROOT/args.entities,dtype=str,keep_default_na=False)
    dz=entities[entities.entity_type=='disease'].drop_duplicates('entity_id').set_index('entity_id')
    diseases=sorted(assoc.disease_id.unique()); ncrnas=sorted(assoc.ncrna_id.unique())
    di={d:i for i,d in enumerate(diseases)}; ni={n:i for i,n in enumerate(ncrnas)}
    universe={t:sorted(g.ncrna_id.unique()) for t,g in assoc.groupby('ncrna_type')}
    known={(d,t):set(g.ncrna_id) for (d,t),g in assoc.groupby(['disease_id','ncrna_type'])}
    # disease metadata only
    if args.similarity_field=='doid_ancestors':
        mesh={d:{x.strip() for x in str(dz.loc[d].doid_ancestors).split(';') if x.strip()} for d in diseases}
    else:
        mesh={d:ancestors(dz.loc[d].mesh_tree) for d in diseases}
    name={d:tokens(dz.loc[d].disease_name) for d in diseases}
    S=np.zeros((len(diseases),len(diseases)),dtype=np.float32)
    for i,d in enumerate(diseases):
        for j in range(i+1,len(diseases)):
            e=diseases[j]
            s=(1-args.name_weight)*jac(mesh[d],mesh[e])+args.name_weight*jac(name[d],name[e])
            S[i,j]=S[j,i]=s
        S[i,i]=1.0
    split=pd.read_csv(ROOT/args.split,dtype=str,keep_default_na=False)
    split=split[(split.repeat==args.repeat)&(split.fold==args.fold)]
    train=split[split.partition=='train'][['disease_id','ncrna_id','ncrna_type']].drop_duplicates()
    test=split[split.partition=='test'][['disease_id','ncrna_id','ncrna_type']].drop_duplicates()
    train_d=sorted(train.disease_id.unique())
    td_idx=np.array([di[d] for d in train_d])
    # ncRNA x train-disease indicator
    rows=[ni[n] for n in train.ncrna_id]; cols=[train_d.index(d) for d in train.disease_id]
    A=csr_matrix((np.ones(len(rows),dtype=np.float32),(rows,cols)),shape=(len(ncrnas),len(train_d)))
    # propagate disease similarity through training associations
    P=A @ S[td_idx][:,td_idx].T  # ncrna x train_d? wrong: need A @ sim(train_d, target)
    # Compute per target disease directly: weighted average of A columns.
    # Keep a dense ncrna x train_d matrix for fast column sums.
    Ad=A.toarray()
    norm=np.maximum(S[td_idx][:,td_idx].sum(0),1e-8)
    per={}
    for disease,group in test.groupby('disease_id'):
        # similarities between this test disease and training diseases
        w=S[di[disease],td_idx].astype(np.float32)
        if w.sum()>0:
            scores=Ad @ w
        else:
            scores=np.zeros(len(ncrnas),dtype=np.float32)
        vals=[]
        for t,tg in group.groupby('ncrna_type'):
            cand=[n for n in universe[t] if n not in known.get((disease,t),set())]
            base=np.asarray([scores[ni[n]] for n in cand],dtype=float)
            for row in tg.itertuples():
                target=float(scores[ni[row.ncrna_id]])
                vals.append(1.0/rank_of(target,base))
        per[disease]=float(np.mean(vals)) if vals else None
    values=[v for v in per.values() if v is not None]
    out={'split':args.split,'repeat':args.repeat,'fold':args.fold,'model':'label_propagation_disease_similarity',
         'name_weight':args.name_weight,'test_pairs':int(len(test)),'test_diseases':int(len(per)),
         'macro_mrr':float(np.mean(values)) if values else None,'coverage':1.0 if values else 0.0,
         'per_disease':{str(k):v for k,v in per.items() if v is not None},'note':'One-step label propagation through disease ontology/name similarity; training labels only; unsupported target excluded.'}
    Path(ROOT/args.out).write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out,indent=2))
if __name__=='__main__': main()
