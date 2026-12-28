from pathlib import Path
import os
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib import font_manager
import numpy as np
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':6.2})
# Bentham graphical abstract area: 17 cm x 5 cm (6.693 x 1.969 in), 600 dpi
fig=plt.figure(figsize=(6.693,1.969),dpi=600,facecolor='white')
fig.patch.set_facecolor('white')
# Coordinates in figure fraction
blue='#3B6EA8'; green='#2E8B57'; orange='#D9822B'; red='#B94A48'; grey='#555555'; light='#F4F8FC'; border='#A6C0DC'
fig.text(0.5,0.955,'COLD-AUDIT: coverage-aware, ontology-tiered, leakage-free disease-cold evaluation',ha='center',va='top',fontsize=8.0,fontweight='bold',color='black')
# three panels
panels=[(0.015,0.20,0.30,0.69),(0.335,0.20,0.30,0.69),(0.655,0.20,0.33,0.69)]
for x,y,w,h in panels:
    fig.add_artist(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.008,rounding_size=0.012',transform=fig.transFigure,facecolor='white',edgecolor=border,linewidth=0.9))
# Panel 1
x,y,w,h=panels[0]
fig.text(x+0.012,y+h-0.03,'1. Benchmark',fontsize=7.4,fontweight='bold',va='top')
fig.text(x+0.012,y+h-0.115,'HMDD v4.0',fontsize=6.4,color=blue,fontweight='bold')
fig.text(x+0.012,y+h-0.170,'LncRNADisease v3.0',fontsize=6.4,color=blue,fontweight='bold')
fig.text(x+0.012,y+h-0.225,'CircR2Disease v2.0',fontsize=6.4,color=blue,fontweight='bold')
fig.text(x+0.012,y+h-0.295,'miRNA · lncRNA · circRNA',fontsize=5.7,color=grey)
fig.text(x+0.012,y+h-0.355,'MeSH primary · DOID sensitivity',fontsize=5.7,color=grey)
# stats row
fig.text(x+0.010,y+0.115,'44,273',fontsize=8.5,color=blue,fontweight='bold')
fig.text(x+0.010,y+0.075,'pairs',fontsize=5.5,color=grey)
fig.text(x+0.110,y+0.115,'2,723',fontsize=8.5,color=blue,fontweight='bold')
fig.text(x+0.110,y+0.075,'strings',fontsize=5.5,color=grey)
fig.text(x+0.200,y+0.115,'11',fontsize=8.5,color=blue,fontweight='bold')
fig.text(x+0.200,y+0.075,'splits',fontsize=5.5,color=grey)
# Panel 2
x,y,w,h=panels[1]
fig.text(x+0.012,y+h-0.03,'2. Disease-cold',fontsize=7.4,fontweight='bold',va='top')
# training box
fig.add_artist(FancyBboxPatch((x+0.015,y+h-0.28),0.11,0.16,boxstyle='round,pad=0.006,rounding_size=0.008',transform=fig.transFigure,facecolor=light,edgecolor=border,linewidth=0.7))
fig.text(x+0.070,y+h-0.20,'Training\ngraph',ha='center',va='center',fontsize=5.5,color=grey)
# arrow
fig.add_artist(FancyArrowPatch((x+0.130,y+h-0.205),(x+0.210,y+h-0.205),arrowstyle='-|>',mutation_scale=5,color=grey,linewidth=0.8,transform=fig.transFigure))
# test box
fig.add_artist(FancyBboxPatch((x+0.220,y+h-0.29),0.070,0.18,boxstyle='round,pad=0.006,rounding_size=0.008',transform=fig.transFigure,facecolor='#FDF2E9',edgecolor='#E2B96A',linewidth=0.7))
fig.text(x+0.255,y+h-0.20,'Test set\nunseen\ndiseases\nno training\nedges',ha='center',va='center',fontsize=4.2,color='#7A4A20')
fig.text(x+0.012,y+0.155,'MeSH/DOID tiering · A1–A15/A6b',fontsize=5.5,color=grey)
fig.text(x+0.012,y+0.105,'Unsupported predictions ≠ chance',fontsize=5.7,color=blue,fontweight='bold')
fig.text(x+0.012,y+0.055,'11 split families · coverage-aware',fontsize=5.5,color=grey)
# Panel 3
x,y,w,h=panels[2]
fig.text(x+0.012,y+h-0.03,'3. Primary result',fontsize=7.4,fontweight='bold',va='top')
# bar chart axes inset
ax=fig.add_axes([x+0.040,y+0.27,w-0.060,h-0.42])
ax.set_zorder(30); ax.patch.set_alpha(1.0)
labels=['GraphSAGE','GCN','LP','Popularity']; vals=[0.0945,0.0580,0.1196,0.1014]
colors=[blue,'#6B8FAF',green,orange]
bars=ax.bar(range(4),vals,color=colors,width=0.65)
for b,v in zip(bars,vals): ax.text(b.get_x()+b.get_width()/2,v+0.004,f'{v:.4f}',ha='center',va='bottom',fontsize=5.6)
ax.set_ylim(0,0.135); ax.set_ylabel('',fontsize=5.0,labelpad=0); ax.set_xticks(range(4)); ax.set_xticklabels(labels,fontsize=4.2)
ax.tick_params(axis='y',labelsize=4.2,pad=1); ax.tick_params(axis='x',length=0,pad=1)
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False); ax.spines['left'].set_linewidth(0.5); ax.spines['bottom'].set_linewidth(0.5)
ax.grid(axis='y',color='#E6E6E6',linewidth=0.4); ax.set_axisbelow(True)
# notes
fig.text(x+0.012,y+0.175,'Chance 0.0053; family/degree below chance',fontsize=4.9,color=red,fontweight='bold')
fig.text(x+0.012,y+0.130,'GCN 3-seed mean; GraphSAGE fold/seed mean',fontsize=4.7,color=grey)
fig.text(x+0.012,y+0.085,'Matrix completion 0/5,580',fontsize=4.9,color=grey)
# footer
fig.text(0.5,0.135,'Protocol + benchmark + direction-aware evidence  •  not a new predictor',ha='center',va='center',fontsize=6.8,color='#2C5D8A',fontweight='bold')
fig.text(0.5,0.045,'Disease-cold vs temporal-cold: direction determines the baseline; family/degree splits are below chance',ha='center',va='center',fontsize=5.3,color='black')
outs=[('submission_cbio/CurrentBioinformatics_Graphical_Abstract.tiff','tiff'),('submission_cbio/CurrentBioinformatics_Graphical_Abstract.pdf','pdf'),('submission_cbio/CurrentBioinformatics_Graphical_Abstract.eps','eps'),('submission_cbio/CurrentBioinformatics_Graphical_Abstract.png','png')]
for fn,fmt in outs:
 if fmt=='tiff': fig.savefig(ROOT/fn,dpi=600,format='tiff',pil_kwargs={'compression':'tiff_lzw'})
 elif fmt=='pdf': fig.savefig(ROOT/fn,dpi=600,format='pdf')
 elif fmt=='eps': fig.savefig(ROOT/fn,dpi=600,format='eps')
 else: fig.savefig(ROOT/fn,dpi=600)
plt.close(fig)
print('saved',outs)
