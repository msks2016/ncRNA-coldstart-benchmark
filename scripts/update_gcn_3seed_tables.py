from pathlib import Path
import pandas as pd
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'submission_jcb'
gcn={'random':'0.0608 ± 0.0039','family_miRNA':'0.0014 ± 0.0002','degree_matched':'0.0011 ± 0.0001','disease_closure':'0.0586 ± 0.0106','disease_heldout':'0.0580 ± 0.0188','temporal_2019':'0.0239 ± 0.0051'}
# Table 6 xlsx
p=OUT/'Tables/Table_6.xlsx'; d=pd.read_excel(p,dtype=str)
for k,v in gcn.items(): d.loc[d.Split==k,'GCN']=v
d.to_excel(p,index=False)
# main table 6
p=OUT/'JCB_Manuscript.docx'; doc=Document(p)
for t in doc.tables:
 for row in t.rows:
  if not row.cells: continue
  split=row.cells[0].text.strip()
  if split in gcn and len(row.cells)>=4:
   cell=row.cells[3]
   for para in cell.paragraphs:
    for r in para.runs: r.text=gcn[split]
# note
for para in doc.paragraphs:
 if para.text.startswith('Rows are split families at repeat 0 and fold 0. The primary disease_heldout GCN row'):
  for r in list(para.runs): r._element.getparent().remove(r._element)
  r=para.add_run('Rows are split families at repeat 0 and fold 0. All GCN rows are mean ± SD over three seeds. Matrix completion coverage (fraction of test pairs scoreable) is in parentheses; — means no scoreable pairs. LP and GCN are published generic baselines; content and GraphSAGE/MLP results are reported in Tables 3 and 4.')
  r.font.name='Times New Roman'; r.font.size=Pt(8); r.italic=True
  break
# limitations
for para in doc.paragraphs:
 if para.text.startswith('Baseline scope. The six-split LP/popularity/matrix comparison uses repeat 0 and fold 0'):
  for r in list(para.runs): r._element.getparent().remove(r._element)
  r=para.add_run('Baseline scope. The six-split LP/popularity/matrix comparison uses repeat 0 and fold 0; all six GCN rows are three-seed means, while GraphSAGE remains a one-split stress test and content results are reported in Table 3 rather than the six-split table. We did not reimplement a domain-specific published ncRNA predictor; label propagation is a generic published similarity baseline. A full 11-split table for popularity, LP and matrix completion is provided as Online Resource 5; GCN was not run on the DOID layer. LP uses disease ontology and name similarity, so its disease-cold advantage is an ontology-proximity result, not a general predictive claim.')
  r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
  break
doc.save(p)
# supplementary table S5 cells
sp=OUT/'JCB_Supplementary_Information.docx'; sd=Document(sp)
for t in sd.tables:
 for row in t.rows:
  if not row.cells: continue
  split=row.cells[0].text.strip()
  if split in gcn and len(row.cells)>=4:
   cell=row.cells[3]
   for para in cell.paragraphs:
    for r in para.runs: r.text=gcn[split]
sd.save(sp)
# Table S5 xlsx
p=OUT/'Tables/Table_S5_full_11_splits.xlsx'; d=pd.read_excel(p,dtype=str)
for k,v in gcn.items(): d.loc[d.Split==k,'GCN']=v
d.to_excel(p,index=False)
print('tables updated')
