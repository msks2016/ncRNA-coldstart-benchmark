from pathlib import Path
import pandas as pd
from docx import Document
from docx.shared import Pt,Cm
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'submission_jcb'
rows=[['Split','Popularity','Label propagation','GCN','Matrix completion'],
['random','0.0938','0.0911','0.0608 ± 0.0039','0.0527 (98.1%)'],
['family_miRNA','0.00087','0.00109','0.0014 ± 0.0002','0.00132 (96.4%)'],
['degree_matched','0.00085','0.00107','0.0011 ± 0.0001','0.00126 (97.4%)'],
['disease_closure','0.1298','0.1146','0.0586 ± 0.0106','— (0%)'],
['disease_heldout','0.1014','0.1196','0.0580 ± 0.0188','— (0%)'],
['doid_cancer_heldout','0.0770','0.0756','—','— (0%)'],
['doid_disease_closure','0.0704','0.0697','—','— (0%)'],
['doid_disease_closure_strict','0.1148','0.1128','—','— (0%)'],
['temporal_2019','0.0859','0.0600','0.0239 ± 0.0051','0.0322 (76.0%)'],
['temporal_2020','0.0898','0.0864','0.0518','0.0428 (90.0%)'],
['temporal_2021','0.0862','0.0851','0.0538','0.0406 (93.7%)']]
pd.DataFrame(rows[1:],columns=rows[0]).to_excel(OUT/'Tables/Table_S5_full_11_splits.xlsx',index=False)
sp=OUT/'JCB_Supplementary_Information.docx'; sd=Document(sp)
s=sd.sections[0]; s.orientation=WD_ORIENT.LANDSCAPE; s.page_width=Cm(29.7); s.page_height=Cm(21); s.left_margin=s.right_margin=Cm(1.4); s.top_margin=s.bottom_margin=Cm(1.4)
sd.add_page_break()
p=sd.add_paragraph(); r=p.add_run('Online Resource 5. Full 11-split baseline table for popularity, label propagation and matrix completion.'); r.bold=True; r.font.name='Times New Roman'; r.font.size=Pt(9)
p=sd.add_paragraph(); r=p.add_run('GCN values for the eight Mesh-based splits are mean ± SD over three seeds; GCN was not run on the DOID layer (—). Matrix completion coverage is shown in parentheses; — means no scoreable pairs.'); r.italic=True; r.font.name='Times New Roman'; r.font.size=Pt(8)
t=sd.add_table(rows=len(rows),cols=5); t.style='Table Grid'
for i,row in enumerate(rows):
 for j,val in enumerate(row):
  cell=t.cell(i,j); cell.text=''; rr=cell.paragraphs[0].add_run(str(val)); rr.font.name='Times New Roman'; rr.font.size=Pt(7.5); rr.bold=(i==0)
b=OxmlElement('w:tblBorders')
for edge in ['top','bottom','insideH']:
 e=OxmlElement(f'w:{edge}'); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),'4'); e.set(qn('w:space'),'0'); e.set(qn('w:color'),'000000'); b.append(e)
for edge in ['left','right','insideV']:
 e=OxmlElement(f'w:{edge}'); e.set(qn('w:val'),'nil'); b.append(e)
tblPr=t._tbl.tblPr
for old in tblPr.findall(qn('w:tblBorders')): tblPr.remove(old)
tblPr.append(b)
sd.save(sp)
print('s5 added')
