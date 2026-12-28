#!/usr/bin/env python3
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'));(ROOT/'.mplconfig').mkdir(exist_ok=True)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
plt.rcParams.update({'font.family':'DejaVu Sans','savefig.dpi':600})
fig,ax=plt.subplots(figsize=(7.4,3.5)); fig.set_size_inches(7.4,3.5)
ax.set_xlim(0,10); ax.set_ylim(0,5); ax.axis('off')
blue='#3B6EA8'; orange='#D07A3A'; grey='#555555'; red='#B94A48'
def box(x,y,w,h,txt,fc='#F3F6FA',ec=blue,fs=8.0):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.05,rounding_size=0.08',facecolor=fc,edgecolor=ec,linewidth=1.2))
 ax.text(x+w/2,y+h/2,txt,ha='center',va='center',fontsize=fs)
box(0.2,2.55,2.75,1.55,'Leakage-free benchmark\n44,273 pairs\n2,723 reviewed strings\n11 split families')
box(3.35,2.55,2.55,1.55,'Disease-cold\nevaluation\n(no test disease\nin training)',fc='#FFF4E8',ec=orange,fs=8.4)
ax.add_patch(FancyArrowPatch((2.95,3.3),(3.35,3.3),arrowstyle='-|>',mutation_scale=12,color=grey,linewidth=1.2))
ax.add_patch(FancyArrowPatch((5.9,3.3),(6.35,3.3),arrowstyle='-|>',mutation_scale=12,color=grey,linewidth=1.2))
# result panel
ax.text(8.0,4.35,'Test macro MRR',ha='center',va='center',fontsize=8.6,fontweight='bold')
base=2.15; h1=0.10094*8; h2=0.10144*8
ax.add_patch(Rectangle((7.05,base),0.65,h1,facecolor=blue,edgecolor='white'))
ax.add_patch(Rectangle((8.45,base),0.65,h2,facecolor=orange,edgecolor='white'))
ax.text(7.375,base+h1+0.06,'0.1009',ha='center',va='bottom',fontsize=7.8)
ax.text(8.775,base+h2+0.06,'0.1014',ha='center',va='bottom',fontsize=7.8)
ax.text(7.375,base-0.18,'GraphSAGE',ha='center',va='top',fontsize=7.3)
ax.text(8.775,base-0.18,'Popularity',ha='center',va='top',fontsize=7.3)
ax.text(8.0,1.35,'Δ = −0.00049\n95% CI includes 0\nno advantage',ha='center',va='center',fontsize=7.5,color=red)
# bottom message
ax.text(5.0,0.85,'Content features at or below popularity  •  warm-start matrix completion has no cold path',ha='center',va='center',fontsize=7.8,color='#333333')
ax.text(5.0,0.3,'Benchmark + negative evidence, not a new predictor',ha='center',va='center',fontsize=8.2,fontweight='bold',color=blue)
ax.set_title('Cold-start generalization in ncRNA–disease association prediction',loc='left',fontweight='bold',fontsize=11)
for ext in ['png','tiff']:
 p=ROOT/'manuscript/figures'/f'Graphical_Abstract.{ext}'
 if ext=='tiff': fig.savefig(p,dpi=600,format='tiff',pil_kwargs={'compression':'tiff_lzw'},bbox_inches=None)
 else: fig.savefig(p,dpi=600,bbox_inches=None)
plt.close(fig); print('wrote graphical abstract')
