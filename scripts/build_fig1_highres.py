from pathlib import Path
import os
R=Path('.'); os.environ.setdefault('MPLCONFIGDIR',str(R/'.mplconfig'))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
plt.rcParams.update({'font.family':'DejaVu Sans'})
fig=plt.figure(figsize=(7.0,3.30),dpi=600,facecolor='white')
blue='#2F5D8A'; edge='#A6C0DC'; light='#F4F8FC'
fig.text(.5,.965,'COLD-AUDIT benchmark construction and evaluation pipeline',ha='center',va='top',fontsize=11.5,fontweight='bold')
stages=[
('1. Raw sources','HMDD v4.0\nLncRNADisease v3.0\nCircR2Disease v2.0\n69,362 records'),
('2. Deduplicate','Case and whitespace\nnormalization\n44,273 unique pairs\n9,908 ncRNAs'),
('3. Harmonize','2,723 disease strings\n2,485 identifiers\nMeSH primary\nDOID sensitivity'),
('4. Split','11 family/temporal\nconfigurations\nup to 10 repeats\nno test/val in train'),
('5. Audit','A1–A15 and A6b\ntier-bypass and\nentity checks\nmanifest hashes'),
('6. Evaluate','Disease-cold and\ntemporal cold\npopularity, content,\nLP, NCP, GCN, GraphSAGE,\nmatrix completion')]
# 2 rows of 3, easier to read
pos=[(0.025,0.50,0.285,0.36),(0.365,0.50,0.285,0.36),(0.705,0.50,0.270,0.36),
     (0.025,0.06,0.285,0.34),(0.365,0.06,0.285,0.34),(0.705,0.06,0.270,0.34)]
for (x,y,w,h),(title,body) in zip(pos,stages):
 fig.add_artist(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.006,rounding_size=0.012',transform=fig.transFigure,facecolor=light,edgecolor=edge,linewidth=1.1))
 fig.text(x+0.012,y+h-0.025,title,fontsize=8.0,fontweight='bold',va='top',color=blue)
 fig.text(x+0.012,y+h-0.075,body,fontsize=6.5,va='top',color='#222222',linespacing=1.25)
# arrows top row
for x in [0.31,0.65]: fig.add_artist(FancyArrowPatch((x,0.68),(x+0.045,0.68),arrowstyle='-|>',mutation_scale=9,color=blue,linewidth=1.2,transform=fig.transFigure))
# arrow from 3 (top right) to 4 (bottom right) is implied? use down then left; label
fig.add_artist(FancyArrowPatch((0.845,0.49),(0.845,0.42),arrowstyle='-|>',mutation_scale=9,color=blue,linewidth=1.2,transform=fig.transFigure))
fig.add_artist(FancyArrowPatch((0.84,0.42),(0.16,0.42),arrowstyle='-|>',mutation_scale=9,color=blue,linewidth=1.2,transform=fig.transFigure))
fig.add_artist(FancyArrowPatch((0.16,0.42),(0.16,0.39),arrowstyle='-|>',mutation_scale=9,color=blue,linewidth=1.2,transform=fig.transFigure))
for x in [0.31,0.65]: fig.add_artist(FancyArrowPatch((x,0.22),(x+0.045,0.22),arrowstyle='-|>',mutation_scale=9,color=blue,linewidth=1.2,transform=fig.transFigure))
# footer
fig.text(.5,.005,'Disease harmonization precedes all splits; every model is compared with type-matched popularity and analytic chance.',ha='center',va='bottom',fontsize=6.2,color='#444444')
fig.savefig('submission_cbio/Figures/Fig1.tiff',dpi=600,format='tiff',pil_kwargs={'compression':'tiff_lzw'})
fig.savefig('submission_cbio/Figures/Fig1.png',dpi=600)
plt.close(fig)
print('fig1 saved')
