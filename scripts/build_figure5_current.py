from pathlib import Path
import json, os
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
BLUE='#3B6EA8'; RED='#B94A48'
warm=json.load(open(ROOT/'data/processed/v1.1/matrix_completion_random_rank1.json'))
cold=json.load(open(ROOT/'data/processed/v1.1/matrix_completion_cold.json'))
fig,axes=plt.subplots(1,2,figsize=(6.6,2.8))
ax=axes[0]; vals=[warm['coverage']*100,cold['coverage']*100]; bars=ax.bar(['Warm random','Disease-cold'],vals,color=[BLUE,RED],width=.55)
for b,v in zip(bars,vals): ax.text(b.get_x()+b.get_width()/2,v+3,f'{v:.1f}%',ha='center',va='bottom',fontsize=8)
ax.set_ylim(0,110); ax.set_ylabel('Supported test pairs (%)'); ax.set_title('A  Test-pair coverage',loc='left')
ax=axes[1]; vals=[warm['macro_mrr'],0.0]; bars=ax.bar(['Warm random','Disease-cold'],vals,color=[BLUE,RED],width=.55)
ax.text(bars[0].get_x()+bars[0].get_width()/2,vals[0]+.004,f'{vals[0]:.4f}',ha='center',va='bottom',fontsize=8)
ax.text(bars[1].get_x()+bars[1].get_width()/2,.025,'not defined\n(0 supported)',ha='center',va='bottom',fontsize=7.5,color=RED)
ax.set_ylim(0,.14); ax.set_ylabel('Macro MRR'); ax.set_title('B  Ranking performance',loc='left')
fig.tight_layout(rect=[0,0,1,.93])
fig.savefig(ROOT/'submission_biosystems/Figures/Fig5.tiff',dpi=600,format='tiff',pil_kwargs={'compression':'tiff_lzw'})
fig.savefig(ROOT/'submission_biosystems/Fig5_current.png',dpi=600)
plt.close(fig); print('fig5')
