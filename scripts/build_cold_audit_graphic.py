from pathlib import Path
import os
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'));(ROOT/'.mplconfig').mkdir(exist_ok=True)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle
from matplotlib.lines import Line2D
plt.rcParams.update({'font.family':'DejaVu Sans','savefig.dpi':600})
fig,ax=plt.subplots(figsize=(7.6,4.2)); fig.set_size_inches(7.6,4.2)
ax.set_xlim(0,10); ax.set_ylim(0,5.6); ax.axis('off')
blue='#3B6EA8'; orange='#D07A3A'; green='#2E8B57'; red='#B94A48'; grey='#555555'
def panel(x,y,w,h):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.05,rounding_size=0.08',facecolor='white',edgecolor='#CBD5E1',linewidth=1.0))
# title
ax.text(0.18,5.38,'COLD-AUDIT: coverage-aware, ontology-tiered, leakage-free disease-cold evaluation',ha='left',va='center',fontsize=9.2,fontweight='bold')
# panels
panel(0.18,1.55,2.98,3.15); panel(3.32,1.55,2.95,3.15); panel(6.42,1.55,3.40,3.15)
# ---------- panel 1
ax.text(0.38,4.42,'1. Benchmark',ha='left',va='center',fontsize=8.0,fontweight='bold')
for i,name in enumerate(['HMDD v4.0','LncRNADisease v3.0','CircR2Disease v2.0']):
 y=3.92-i*0.40
 ax.add_patch(FancyBboxPatch((0.38,y-0.13),2.58,0.28,boxstyle='round,pad=0.02,rounding_size=0.05',facecolor='#EDF4FB',edgecolor='#D6E6F5',linewidth=0.5))
 ax.text(0.50,y+0.00,name,ha='left',va='center',fontsize=6.8,fontweight='bold')
ax.text(0.40,2.52,'miRNA  ·  lncRNA  ·  circRNA',ha='left',va='center',fontsize=6.6,color=grey)
ax.text(0.40,2.25,'MeSH primary  ·  DOID sensitivity',ha='left',va='center',fontsize=6.4,color=grey)
ax.add_patch(FancyBboxPatch((0.40,1.66),1.12,0.45,boxstyle='round,pad=0.02,rounding_size=0.05',facecolor='#F7FAFD',edgecolor='#D6E6F5'))
ax.add_patch(FancyBboxPatch((1.60,1.66),1.12,0.45,boxstyle='round,pad=0.02,rounding_size=0.05',facecolor='#F7FAFD',edgecolor='#D6E6F5'))
ax.text(0.96,1.95,'44,273',ha='center',va='center',fontsize=7.2,fontweight='bold'); ax.text(0.96,1.78,'pairs',ha='center',va='center',fontsize=5.8)
ax.text(2.16,1.95,'2,723',ha='center',va='center',fontsize=7.2,fontweight='bold'); ax.text(2.16,1.78,'strings',ha='center',va='center',fontsize=5.8)
ax.text(2.88,1.88,'11\nsplits',ha='center',va='center',fontsize=6.2,fontweight='bold',color=blue)
# ---------- panel 2
ax.text(3.52,4.42,'2. Disease-cold',ha='left',va='center',fontsize=8.0,fontweight='bold')
ax.add_patch(FancyBboxPatch((3.55,2.85),1.15,1.15,boxstyle='round,pad=0.03,rounding_size=0.05',facecolor='#F7FAFD',edgecolor='#CBD5E1',linewidth=0.7))
ax.text(4.12,3.82,'Training graph',ha='center',va='center',fontsize=6.2,fontweight='bold')
for (x,y) in [(3.80,3.50),(4.12,3.58),(4.44,3.38),(4.12,3.18)]:
 ax.add_patch(Circle((x,y),0.075,facecolor='#7FB3D5',edgecolor='white',linewidth=0.5))
for a,b in [((3.80,3.50),(4.12,3.58)),((4.12,3.58),(4.44,3.38)),((3.80,3.50),(4.12,3.18)),((4.12,3.58),(4.12,3.18)),((4.44,3.38),(4.12,3.18))]:
 ax.add_line(Line2D([a[0],b[0]],[a[1],b[1]],color='#AAB7C4',linewidth=0.7,zorder=0))
ax.add_patch(FancyArrowPatch((4.76,3.42),(5.05,3.42),arrowstyle='-|>',mutation_scale=9,color=grey,linewidth=0.9))
ax.text(4.91,3.60,'no test\nleakage',ha='center',va='center',fontsize=5.0,color=red)
ax.add_patch(FancyBboxPatch((5.12,2.85),0.98,1.15,boxstyle='round,pad=0.03,rounding_size=0.05',facecolor='#FFF7ED',edgecolor='#F0C9A8',linewidth=0.7))
ax.text(5.61,3.72,'Test set',ha='center',va='center',fontsize=6.4,fontweight='bold')
ax.text(5.61,3.35,'unseen\ndiseases',ha='center',va='center',fontsize=6.0,color=red)
ax.text(5.61,3.00,'no training\nassociations',ha='center',va='center',fontsize=5.0,color=grey)
ax.text(3.52,2.45,'MeSH/DOID tiering · A1–A15/A6b',ha='left',va='center',fontsize=5.9,color=grey)
ax.text(3.52,2.14,'Unsupported predictions ≠ chance',ha='left',va='center',fontsize=5.9,color=blue,fontweight='bold')
ax.text(3.52,1.82,'11 split families · coverage-aware',ha='left',va='center',fontsize=5.9,color=grey)
# ---------- panel 3
ax.text(6.62,4.42,'3. Primary result',ha='left',va='center',fontsize=8.0,fontweight='bold')
base=2.40; scale=13.0
vals=[('GraphSAGE',0.0945,blue),('GCN',0.0580,'#5D8AA8'),('LP',0.1196,green),('Popularity',0.1014,orange)]
xs=[6.80,7.52,8.24,9.20]; width=0.48
for (lab,val,col),x in zip(vals,xs):
 h=val*scale
 ax.add_patch(Rectangle((x,base),width,h,facecolor=col,edgecolor='white',linewidth=0.4))
 ax.text(x+width/2,base+h+0.03,f'{val:.4f}',ha='center',va='bottom',fontsize=6.2,fontweight='bold' if lab=='Popularity' else 'normal')
 ax.text(x+width/2,base-0.14,lab,ha='center',va='top',fontsize=5.6)
for yv in [0.00,0.04,0.08,0.12]:
 yy=base+yv*scale
 ax.text(6.70,yy,f'{yv:.2f}',ha='right',va='center',fontsize=4.9,color=grey)
 ax.plot([6.74,9.55],[yy,yy],color='#E5E7EB',linewidth=0.4,zorder=-1)
ax.text(6.62,1.88,'GCN = 3-seed mean ± SD (0.058 ± 0.019)',ha='left',va='center',fontsize=5.3,color=grey)
ax.text(6.62,1.63,'Matrix completion: 0 / 5,580 scored  ·  content ≤ popularity',ha='left',va='center',fontsize=5.3,color='#333333')
# footer
ax.text(5.0,0.95,'Protocol + benchmark + direction-aware evidence  •  not a new predictor',ha='center',va='center',fontsize=7.4,fontweight='bold',color=blue)
ax.text(5.0,0.48,'Disease-cold ≠ ncRNA-cold: LP fails when the target ncRNA or family is unseen',ha='center',va='center',fontsize=6.0,color='#333333')
# save
out=ROOT/'submission_jcb'
for ext in ['png','tiff']:
 p=out/f'JCB_Graphical_Abstract_updated.{ext}'
 if ext=='tiff': fig.savefig(p,dpi=600,format='tiff',pil_kwargs={'compression':'tiff_lzw'},bbox_inches='tight')
 else: fig.savefig(p,dpi=600,bbox_inches='tight')
plt.close(fig); print('wrote')
