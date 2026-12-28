from pathlib import Path
import pandas as pd
from docx import Document
from docx.shared import Pt,Cm
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'submission_jcb'
# Table S5 values
rows=[['Split','Popularity','Label propagation','GCN','Matrix completion'],
['random','0.0938','0.0911','0.0638','0.0527 (98.1%)'],
['family_miRNA','0.00087','0.00109','0.00134','0.00132 (96.4%)'],
['degree_matched','0.00085','0.00107','0.00099','0.00126 (97.4%)'],
['disease_closure','0.1298','0.1146','0.0476','— (0%)'],
['disease_heldout','0.1014','0.1196','0.0580 ± 0.0188','— (0%)'],
['doid_cancer_heldout','0.0770','0.0756','—','— (0%)'],
['doid_disease_closure','0.0704','0.0697','—','— (0%)'],
['doid_disease_closure_strict','0.1148','0.1128','—','— (0%)'],
['temporal_2019','0.0859','0.0600','0.0297','0.0322 (76.0%)'],
['temporal_2020','0.0898','0.0864','0.0518','0.0428 (90.0%)'],
['temporal_2021','0.0862','0.0851','0.0538','0.0406 (93.7%)']]
pd.DataFrame(rows[1:],columns=rows[0]).to_excel(OUT/'Tables/Table_S5_full_11_splits.xlsx',index=False)
# Update JCB main table/caption/limitation/supplement list
p=OUT/'JCB_Manuscript.docx'; d=Document(p)
# table 6 primary GCN cell
for t in d.tables:
 for row in t.rows:
  if row.cells and row.cells[0].text.strip()=='disease_heldout' and len(row.cells)>=4:
   cell=row.cells[3]
   for para in cell.paragraphs:
    for r in para.runs:
     if r.text=='0.0769': r.text='0.0580 ± 0.0188'
# Table 6 note
for para in d.paragraphs:
 if para.text.startswith('Rows are split families at repeat 0 and fold 0. Matrix completion coverage'):
  for r in list(para.runs): r._element.getparent().remove(r._element)
  r=para.add_run('Rows are split families at repeat 0 and fold 0. The primary disease_heldout GCN row is mean ± SD over three seeds; other GCN cells are single-seed. Matrix completion coverage (fraction of test pairs scoreable) is in parentheses; — means no scoreable pairs. LP and GCN are published generic baselines; content and GraphSAGE/MLP results are reported in Tables 3 and 4.')
  r.font.name='Times New Roman'; r.font.size=Pt(8); r.italic=True
  break
# Limitations paragraph
for para in d.paragraphs:
 if para.text.startswith('Baseline scope. The label-propagation and GCN comparison'):
  for r in list(para.runs): r._element.getparent().remove(r._element)
  r=para.add_run('Baseline scope. The six-split LP/popularity/matrix comparison uses repeat 0 and fold 0; the primary disease-cold GCN row is a three-seed mean, while other GCN splits are single-seed. GraphSAGE remains a one-split stress test, and content results are reported in Table 3 rather than the six-split table. We did not reimplement a domain-specific published ncRNA predictor; label propagation is a generic published similarity baseline. A full 11-split table for popularity, LP and matrix completion is provided as Online Resource 5; GCN was not run on the DOID layer. LP uses disease ontology and name similarity, so its disease-cold advantage is an ontology-proximity result, not a general predictive claim.')
  r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
  break
# Supplementary list add Online Resource 5
for para in d.paragraphs:
 if para.text.strip().startswith('Online Resource 4: raw-input hashes'):
  new=para.insert_paragraph_before('Online Resource 5: full 11-split baseline table for popularity, label propagation and matrix completion (GCN not run on the DOID layer).')
  for r in new.runs: r.font.name='Times New Roman'; r.font.size=Pt(10)
  break
# save then reinsert images if needed
d.save(p)
d=Document(p)
if len(d.inline_shapes)==0:
 from docx.shared import Inches
 from PIL import Image
 tmp=Path('/tmp/jcb_seedfigs'); tmp.mkdir(exist_ok=True)
 for n in range(1,7): Image.open(f'submission_cbc/Figures/Figure_{n}.tiff').convert('RGB').save(tmp/f'fig{n}.png')
 for para in list(d.paragraphs):
  t=para.text.strip()
  if t.startswith('Fig. '):
   n=int(t.split()[1].rstrip('.'))
   new=para.insert_paragraph_before(); new.alignment=WD_ALIGN_PARAGRAPH.CENTER
   new.add_run().add_picture(str(tmp/f'fig{n}.png'),width=Inches(6.2))
 d.save(p)
print('jcb main updated',len(Document(p).inline_shapes))
# Add Table S5 page to supplementary
sp=OUT/'JCB_Supplementary_Information.docx'; sd=Document(sp)
s=sd.sections[0]; s.orientation=WD_ORIENT.LANDSCAPE; s.page_width=Cm(29.7); s.page_height=Cm(21); s.left_margin=s.right_margin=Cm(1.4); s.top_margin=s.bottom_margin=Cm(1.4)
sd.add_page_break()
p=sd.add_paragraph(); r=p.add_run('Online Resource 5. Full 11-split baseline table for popularity, label propagation and matrix completion.'); r.bold=True; r.font.name='Times New Roman'; r.font.size=Pt(9)
p=sd.add_paragraph(); r=p.add_run('The primary disease_heldout GCN entry is mean ± SD over three seeds; other GCN entries are single-seed. GCN was not run on the DOID layer (—). Matrix completion coverage is shown in parentheses; — means no scoreable pairs.'); r.italic=True; r.font.name='Times New Roman'; r.font.size=Pt(8)
t=sd.add_table(rows=len(rows),cols=5); t.style='Table Grid'
for i,row in enumerate(rows):
 for j,val in enumerate(row):
  cell=t.cell(i,j); cell.text=''; rr=cell.paragraphs[0].add_run(str(val)); rr.font.name='Times New Roman'; rr.font.size=Pt(7.5); rr.bold=(i==0)
# horizontal rules
b=OxmlElement('w:tblBorders')
for edge in ['top','bottom','insideH']:
 e=OxmlElement(f'w:{edge}'); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),'4'); e.set(qn('w:space'),'0'); e.set(qn('w:color'),'000000'); b.append(e)
for edge in ['left','right','insideV']:
 e=OxmlElement(f'w:{edge}'); e.set(qn('w:val'),'nil'); b.append(e)
tblPr=t._tbl.tblPr
for old in tblPr.findall(qn('w:tblBorders')): tblPr.remove(old)
tblPr.append(b)
sd.save(sp)
print('supp updated')
