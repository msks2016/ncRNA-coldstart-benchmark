#!/usr/bin/env python3
"""Published GCN baseline for COLD-AUDIT (Kipf & Welling, 2017)."""
from __future__ import annotations
import argparse, hashlib, json, math, random
from pathlib import Path
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

ROOT=Path(__file__).resolve().parents[1]
SEED=20261112

def h(text,mod): return int(hashlib.md5(str(text).encode()).hexdigest()[:8],16)%mod
def rank_of(target,base):
    greater=int((base>target).sum()); equal=int((base==target).sum())
    return greater+1.0+equal/2.0

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--split',default='splits/v1.1/disease_heldout/assignments.csv')
    ap.add_argument('--repeat',default='0'); ap.add_argument('--fold',default='0')
    ap.add_argument('--hidden',type=int,default=64); ap.add_argument('--epochs',type=int,default=80)
    ap.add_argument('--out',required=True)
    ap.add_argument('--seed',type=int,default=20261112)
    ap.add_argument('--assoc',default='data/processed/v1.1/associations_mesh_main_v1.csv')
    ap.add_argument('--entities',default='data/processed/v1.1/entities_mesh_main_v1.csv')
    ap.add_argument('--feature-field',default='mesh_tree')
    args=ap.parse_args()
    torch.manual_seed(args.seed); np.random.seed(args.seed); random.seed(args.seed)
    assoc=pd.read_csv(ROOT/args.assoc,dtype=str,keep_default_na=False)
    assoc=assoc[['ncrna_id','ncrna_type','disease_id','disease_name','mesh_tree']].drop_duplicates()
    entities=pd.read_csv(ROOT/args.entities,dtype=str,keep_default_na=False)
    dmeta=entities[entities.entity_type=='disease'].drop_duplicates('entity_id').set_index('entity_id')
    split=pd.read_csv(ROOT/args.split,dtype=str,keep_default_na=False)
    split=split[(split.repeat==args.repeat)&(split.fold==args.fold)]
    ncrnas=sorted(assoc.ncrna_id.unique()); diseases=sorted(assoc.disease_id.unique())
    ni={n:i for i,n in enumerate(ncrnas)}; di={d:i for i,d in enumerate(diseases)}
    nn_,nd=len(ncrnas),len(diseases); off=nn_; total=nn_+nd
    type_of=assoc.drop_duplicates('ncrna_id').set_index('ncrna_id').ncrna_type.to_dict()
    types=sorted(assoc.ncrna_type.unique()); tidx={t:i for i,t in enumerate(types)}
    known=assoc.groupby('disease_id').ncrna_id.agg(set).to_dict()
    train=split[split.partition=='train'][['disease_id','ncrna_id','ncrna_type']].drop_duplicates()
    ddeg=train.groupby('disease_id').size().to_dict(); ndeg=train.groupby('ncrna_id').size().to_dict()
    seq={}
    sp=ROOT/'data/interim/ncrna_sequence_features_v2.csv'
    if sp.exists():
        sdf=pd.read_csv(sp,dtype=str,keep_default_na=False)
        for r in sdf.itertuples(): seq[r.ncrna_id]=np.asarray([float(x) for x in r[2:]],dtype=np.float32)
    nfeat=np.zeros((nn_,87),dtype=np.float32)
    for n in ncrnas:
        nfeat[ni[n],tidx[type_of[n]]]=1.0; nfeat[ni[n],3]=math.log1p(ndeg.get(n,0))
        if n in seq: nfeat[ni[n],4:]=seq[n]
    dfeat=np.zeros((nd,99),dtype=np.float32)
    for d in diseases:
        r=dmeta.loc[d]
        if args.feature_field=='doid_ancestors':
            for anc in str(r.doid_ancestors).split(';'):
                anc=anc.strip()
                if anc: dfeat[di[d],h(anc,64)]+=1
        else:
            for tree in str(r.mesh_tree).split(';'):
                tree=tree.strip()
                if not tree: continue
                parts=tree.split('.')
                for i in range(1,len(parts)+1): dfeat[di[d],h('.'.join(parts[:i]),64)]+=1
        for tok in str(r.disease_name).lower().split(): dfeat[di[d],64+h(tok,32)]+=1
        dfeat[di[d],96]=1.0 if str(r.is_cancer).lower()=='true' else 0.0
        dfeat[di[d],97]=1.0 if str(r.is_neoplasm).lower()=='true' else 0.0
        dfeat[di[d],98]=math.log1p(ddeg.get(d,0))
    nfeat=torch.tensor((nfeat-nfeat.mean(0))/(nfeat.std(0)+1e-6)); dfeat=torch.tensor((dfeat-dfeat.mean(0))/(dfeat.std(0)+1e-6))
    edges=[]
    for r in train.itertuples():
        u,v=ni[r.ncrna_id],off+di[r.disease_id]; edges += [(u,v),(v,u)]
    edges += [(i,i) for i in range(total)]
    ei=torch.tensor(edges,dtype=torch.long).t().contiguous(); row,col=ei
    deg=torch.zeros(total); deg.index_add_(0,row,torch.ones(row.numel())); deg=deg.clamp(min=1)
    mask_n=(row<nn_) & (col>=off); n_idx=row[mask_n]; d_idx=col[mask_n]-off
    mask_d=(row>=off) & (col<nn_); d_idx2=row[mask_d]-off; n_idx2=col[mask_d]
    deg_n=torch.zeros(nn_); deg_n.index_add_(0,n_idx,torch.ones(n_idx.numel())); deg_n=deg_n.clamp(min=1)
    deg_d=torch.zeros(nd); deg_d.index_add_(0,d_idx2,torch.ones(d_idx2.numel())); deg_d=deg_d.clamp(min=1)
    class GCN(nn.Module):
        def __init__(self,hd):
            super().__init__()
            self.n0=nn.Linear(87,hd); self.d0=nn.Linear(99,hd)
            self.n11=nn.Linear(hd,hd); self.n12=nn.Linear(hd,hd); self.d11=nn.Linear(hd,hd); self.d12=nn.Linear(hd,hd)
            self.n21=nn.Linear(hd,hd); self.n22=nn.Linear(hd,hd); self.d21=nn.Linear(hd,hd); self.d22=nn.Linear(hd,hd)
        def forward(self):
            hn=F.relu(self.n0(nfeat)); hd=F.relu(self.d0(dfeat))
            # layer 1
            nm=torch.zeros_like(hn); dm=torch.zeros_like(hd)
            nm.index_add_(0,n_idx,hd[d_idx]); nm=nm/deg_n.unsqueeze(1)
            dm.index_add_(0,d_idx2,hn[n_idx2]); dm=dm/deg_d.unsqueeze(1)
            hn1=F.relu(self.n11(hn)+self.n12(nm)); hd1=F.relu(self.d11(hd)+self.d12(dm))
            # layer 2
            nm1=torch.zeros_like(hn1); dm1=torch.zeros_like(hd1)
            nm1.index_add_(0,n_idx,hd1[d_idx]); nm1=nm1/deg_n.unsqueeze(1)
            dm1.index_add_(0,d_idx2,hn1[n_idx2]); dm1=dm1/deg_d.unsqueeze(1)
            hn2=F.relu(self.n21(hn1)+self.n22(nm1)); hd2=F.relu(self.d21(hd1)+self.d22(dm1))
            return F.normalize(hn2,dim=1),F.normalize(hd2,dim=1)
    by_type={t:[n for n in ncrnas if type_of[n]==t] for t in types}
    cand_pool={(d,t):[n for n in by_type[t] if n not in known.get(d,set())] for d in diseases for t in types}
    def evaluate(part,model):
        sub=split[split.partition==part][['disease_id','ncrna_id','ncrna_type']].drop_duplicates()
        model.eval()
        with torch.no_grad(): ne,de=model()
        per={}
        for disease,group in sub.groupby('disease_id'):
            vals=[]
            for t,tg in group.groupby('ncrna_type'):
                c=cand_pool.get((disease,t),[])
                if not c: continue
                base=(ne[[ni[n] for n in c]]@de[di[disease]]).numpy()
                for r in tg.itertuples():
                    s=float((ne[ni[r.ncrna_id]]@de[di[disease]]).item())
                    vals.append(1.0/rank_of(s,base))
            per[disease]=float(np.mean(vals)) if vals else None
        return per
    model=GCN(args.hidden); opt=torch.optim.Adam(model.parameters(),lr=0.01,weight_decay=1e-4)
    pos=[(ni[r.ncrna_id],off+di[r.disease_id]) for r in train.itertuples()]
    dtype_of=train.drop_duplicates('disease_id').set_index('disease_id').ncrna_type.to_dict()
    best=-1; best_state=None; bad=0
    for epoch in range(args.epochs):
        model.train(); opt.zero_grad(); ne,de=model()
        pn=torch.tensor([p[0] for p in pos]); pd_=torch.tensor([p[1] for p in pos])
        negn=[]; negd=[]
        for p in pos:
            d=diseases[p[1]-off]; cand=cand_pool.get((d,dtype_of[d]),[])
            if not cand: continue
            negn.append(ni[random.choice(cand)]); negd.append(p[1])
        pos_s=(ne[pn]*de[pd_-off]).sum(1); neg_s=(ne[torch.tensor(negn)]*de[torch.tensor(negd)-off]).sum(1)
        loss=F.binary_cross_entropy_with_logits(torch.cat([pos_s,neg_s]),torch.cat([torch.ones_like(pos_s),torch.zeros_like(neg_s)]))
        loss.backward(); opt.step()
        if (epoch+1)%5==0:
            val=evaluate('val',model)
            v=np.mean([x for x in val.values() if x is not None]) if val else -1
            if v>best: best=v; best_state={k:v.detach().clone() for k,v in model.state_dict().items()}; bad=0
            else:
                bad+=1
                if bad>=10: break
    if best_state: model.load_state_dict(best_state)
    test=evaluate('test',model)
    vals=[x for x in test.values() if x is not None]
    out={'split':args.split,'repeat':args.repeat,'fold':args.fold,'model':'GCN','seed':args.seed,'hidden':args.hidden,'epochs':args.epochs,
         'test_pairs':int(len(split[split.partition=='test'])),'test_diseases':len(test),
         'macro_mrr':float(np.mean(vals)) if vals else None,'coverage':1.0 if vals else 0.0,
         'note':'Published two-layer bipartite GCN baseline; training edges only; target excluded from candidate set.'}
    Path(ROOT/args.out).write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out,indent=2))
if __name__=='__main__': main()
