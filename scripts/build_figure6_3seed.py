from pathlib import Path
import os
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'));(ROOT/'.mplconfig').mkdir(exist_ok=True)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd, numpy as np
plt.rcParams.update({'font.family':'DejaVu Sans','savefig.dpi':600})
files=[ROOT/'data/processed/v1.1/r_graphsage_disease_heldout.csv', ROOT/'data/processed/v1.1/r_graphsage_disease_heldout_seed20261113.csv', ROOT/'data/processed/v1.1/r_graphsage_disease_heldout_seed20261114.csv']
for fold in ['1','2','3','4']:
    for seed in ['20261112','20261113','20261114']:
        files.append(ROOT/f'data/processed/v1.1/r_graphsage_disease_heldout_fold{fold}_seed{seed}.csv')
diffs=[]
for f in files:
    if f.exists():
        df=pd.read_csv(f); diffs.append(float(df.test_mrr.iloc[0]-df.test_pop.iloc[0]))
d=np.asarray(diffs)
fig,axes=plt.subplots(1,2,figsize=(7.2,2.7)); fig.set_size_inches(7.2,2.7)
ax=axes[0]; ax.hist(d,bins=12,color='#3B6EA8',edgecolor='white',linewidth=0.4)
ax.axvline(d.mean(),color='#B94A48',linewidth=1.2)
ax.axvline(0,color='#555555',linewidth=0.8,linestyle='--')
ax.set_xlabel('Run-level MRR difference (GraphSAGE − popularity)')
ax.set_ylabel('Fold/seed runs'); ax.set_title('A',loc='left',fontweight='bold',fontsize=9)
ax.text(0.97,0.95,f'mean {d.mean():.4f}',transform=ax.transAxes,ha='right',va='top',fontsize=8,color='#B94A48')
ax=axes[1]
order=np.argsort(d)
ax.scatter(np.arange(len(d)),d[order],s=18,color='#3B6EA8')
ax.axhline(0,color='#555555',linewidth=0.8,linestyle='--')
ax.axhline(d.mean(),color='#B94A48',linewidth=1.0)
ax.set_xlabel('Fold/seed runs (ranked by difference)'); ax.set_ylabel('MRR difference')
ax.set_title('B',loc='left',fontweight='bold',fontsize=9)
fig.tight_layout()
for ext in ['png','tiff']:
 p=ROOT/f'submission_jcb/Fig6_3seed.{ext}'
 if ext=='tiff': fig.savefig(p,dpi=600,format='tiff',pil_kwargs={'compression':'tiff_lzw'})
 else: fig.savefig(p,dpi=600)
plt.close(fig); print('fig6 saved')
