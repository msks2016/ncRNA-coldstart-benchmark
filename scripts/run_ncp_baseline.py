#!/usr/bin/env python3
"""Network consistency projection (NCP) published baseline, adapted to all ncRNA types.

P = Sn @ A + A @ Sd, where A is the training association matrix, Sd is the
ontology/name disease similarity and Sn is a top-k sequence/family ncRNA
similarity. Training labels only; target excluded; same candidates as COLD-AUDIT.
"""
from __future__ import annotations
import argparse, json, math, re
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix, lil_matrix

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

def build_sn(ncrnas, type_of, seq, entities, topk=40):
    n=len(ncrnas); S=lil_matrix((n,n),dtype=np.float32)
    seq_ids=[x for x in ncrnas if x in seq]
    vec=[]
    for x in seq_ids: vec.append(seq[x])
    V=np.asarray(vec,dtype=np.float32) if vec else np.zeros((0,83),np.float32)
    norms=np.linalg.norm(V,axis=1,keepdims=True); norms[norms==0]=1; V=V/norms
    idx={x:i for i,x in enumerate(seq_ids)}
    family=entities[entities.entity_type=='ncrna'].drop_duplicates('entity_id').set_index('entity_id').family_id.to_dict()
    for i,x in enumerate(ncrnas):
        if x not in idx:
            # family fallback
            f=family.get(x,'')
            if f:
                fam=[j for j,y in enumerate(ncrnas) if family.get(y,'')==f and j!=i][:topk]
                for j in fam: S[i,j]=0.6
            continue
        sims=V[idx[x]] @ V.T
        order=np.argsort(-sims)
        added=0
        for j in order:
            if j==idx[x]: continue
            if added>=topk: break
            S[i,idx[seq_ids[j]]]=max(float(sims[j]),0.0)
            added+=1
    return S.tocsr()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--split',default='splits/v1.1/disease_heldout/assignments.csv')
    ap.add_argument('--assoc',default='data/processed/v1.1/associations_mesh_main_v1.csv')
    ap.add_argument('--entities',default='data/processed/v1.1/entities_mesh_main_v1.csv')
    ap.add_argument('--similarity-field',default='mesh_tree')
    ap.add_argument('--name-weight',type=float,default=0.3)
    ap.add_argument('--repeat',default='0'); ap.add_argument('--fold',default='0')
    ap.add_argument('--out',required=True)
    ap.add_argument('--ncrna-type',default='')
    args=ap.parse_args()
    assoc=pd.read_csv(ROOT/args.assoc,dtype=str,keep_default_na=False)[['ncrna_id','ncrna_type','disease_id']].drop_duplicates()
    if args.ncrna_type:
        assoc=assoc[assoc.ncrna_type==args.ncrna_type]
    entities=pd.read_csv(ROOT/args.entities,dtype=str,keep_default_na=False)
    dz=entities[entities.entity_type=='disease'].drop_duplicates('entity_id').set_index('entity_id')
    diseases=sorted(assoc.disease_id.unique()); ncrnas=sorted(assoc.ncrna_id.unique())
    di={d:i for i,d in enumerate(diseases)}; ni={n:i for i,n in enumerate(ncrnas)}
    universe={t:sorted(g.ncrna_id.unique()) for t,g in assoc.groupby('ncrna_type')}
    known={(d,t):set(g.ncrna_id) for (d,t),g in assoc.groupby(['disease_id','ncrna_type'])}
    if args.similarity_field=='doid_ancestors':
        mesh={d:{x.strip() for x in str(dz.loc[d].doid_ancestors).split(';') if x.strip()} for d in diseases}
    else:
        mesh={d:ancestors(dz.loc[d].mesh_tree) for d in diseases}
    name={d:tokens(dz.loc[d].disease_name) for d in diseases}
    Sd=np.zeros((len(diseases),len(diseases)),dtype=np.float32)
    for i,d in enumerate(diseases):
        for j in range(i+1,len(diseases)):
            e=diseases[j]
            s=(1-args.name_weight)*jac(mesh[d],mesh[e])+args.name_weight*jac(name[d],name[e])
            Sd[i,j]=Sd[j,i]=s
        Sd[i,i]=1.0
    seq={}
    sp=ROOT/'data/interim/ncrna_sequence_features_v2.csv'
    if sp.exists():
        sdf=pd.read_csv(sp,dtype=str,keep_default_na=False)
        for r in sdf.itertuples(): seq[r.ncrna_id]=np.asarray([float(x) for x in r[2:]],dtype=np.float32)
    Sn=build_sn(ncrnas, None, seq, entities)
    split=pd.read_csv(ROOT/args.split,dtype=str,keep_default_na=False)
    split=split[(split.repeat==args.repeat)&(split.fold==args.fold)]
    train=split[split.partition=='train'][['disease_id','ncrna_id','ncrna_type']].drop_duplicates()
    test=split[split.partition=='test'][['disease_id','ncrna_id','ncrna_type']].drop_duplicates()
    if args.ncrna_type:
        train=train[train.ncrna_type==args.ncrna_type]
        test=test[test.ncrna_type==args.ncrna_type]
    rows=[ni[n] for n in train.ncrna_id]; cols=[di[d] for d in train.disease_id]
    A=csr_matrix((np.ones(len(rows),dtype=np.float32),(rows,cols)),shape=(len(ncrnas),len(diseases)))
    def _dense(x):
        return np.asarray(x.todense()) if hasattr(x, 'todense') else np.asarray(x)
    P = _dense(Sn @ A) + _dense(A @ Sd)
    per={}
    for disease,group in test.groupby('disease_id'):
        if disease not in di: continue
        scores=P[:,di[disease]]
        vals=[]
        for t,tg in group.groupby('ncrna_type'):
            cand=[n for n in universe[t] if n not in known.get((disease,t),set())]
            base=np.asarray([scores[ni[n]] for n in cand],dtype=float)
            for row in tg.itertuples():
                target=float(scores[ni[row.ncrna_id]])
                vals.append(1.0/rank_of(target,base))
        per[disease]=float(np.mean(vals)) if vals else None
    vals=[v for v in per.values() if v is not None]
    out={'split':args.split,'repeat':args.repeat,'fold':args.fold,'model':'NCP','test_pairs':int(len(test)),'test_diseases':int(len(per)),
         'macro_mrr':float(np.mean(vals)) if vals else None,'coverage':1.0 if vals else 0.0,
         'per_disease':{str(k):v for k,v in per.items() if v is not None},
         'note':'Network consistency projection P = Sn A + A Sd; training labels only; target excluded.'}
    Path(ROOT/args.out).write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
if __name__=='__main__': main()
