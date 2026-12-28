from pathlib import Path
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parents[1]; p=ROOT/'submission_jcb/JCB_Manuscript.docx'; d=Document(p)
# abstract
abs_text=Path('/tmp/abstract_v2.txt').read_text().strip()
ap=d.paragraphs[2]
for r in list(ap.runs): r._element.getparent().remove(r._element)
r=ap.add_run(abs_text); r.font.name='Times New Roman'; r.font.size=Pt(10); ap.alignment=WD_ALIGN_PARAGRAPH.LEFT
# helper borders
def borders(t):
 b=OxmlElement('w:tblBorders')
 for edge in ['top','bottom','insideH']:
  e=OxmlElement(f'w:{edge}'); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),'4'); e.set(qn('w:space'),'0'); e.set(qn('w:color'),'000000'); b.append(e)
 for edge in ['left','right','insideV']:
  e=OxmlElement(f'w:{edge}'); e.set(qn('w:val'),'nil'); b.append(e)
 tblPr=t._tbl.tblPr
 for old in tblPr.findall(qn('w:tblBorders')): tblPr.remove(old)
 tblPr.append(b)
def make_table(rows,size=8):
 t=d.add_table(rows=len(rows),cols=len(rows[0])); t.style='Table Grid'
 for i,row in enumerate(rows):
  for j,val in enumerate(row):
   cell=t.cell(i,j); cell.text=''; r=cell.paragraphs[0].add_run(str(val)); r.font.name='Times New Roman'; r.font.size=Pt(size); r.bold=(i==0)
 borders(t)
 return t
# find note paragraph (anchor for replacing table6)
note=None
for para in d.paragraphs:
 if para.text.startswith('Rows are split families at repeat 0 and fold 0.'): note=para; break
# update caption
for para in d.paragraphs:
 if para.text.strip().startswith('Table 6. Published baselines across split families'):
  for r in list(para.runs): r._element.getparent().remove(r._element)
  r=para.add_run('Table 6. Published baselines, graph stress tests and matrix completion across split families.'); r.bold=True; r.font.name='Times New Roman'; r.font.size=Pt(9)
  break
# remove old table6 (header Split)
for t in list(d.tables):
 if t.rows and t.rows[0].cells and t.rows[0].cells[0].text.strip()=='Split':
  t._tbl.getparent().remove(t._tbl)
rows6=[['Split','Popularity','LP','NCP','GCN','GraphSAGE','Matrix completion'],
['random','0.0938','0.0911','0.0834','0.0608 ± 0.0039','0.0955*','0.0527 (98.1%)'],
['family_miRNA','0.00087','0.00109','0.00109','0.0014 ± 0.0002','0.00166','0.00132 (96.4%)'],
['degree_matched','0.00085','0.00107','0.00127','0.0011 ± 0.0001','0.00217','0.00126 (97.4%)'],
['disease_closure','0.1298','0.1146','0.1146','0.0460 ± 0.0144','0.1251','— (0%)'],
['disease_heldout','0.1014','0.1196','0.1196','0.0580 ± 0.0188','0.1009','— (0%)'],
['temporal_2019','0.0859','0.0600','0.0589','0.0239 ± 0.0051','0.0912','0.0322 (76.0%)']]
t6=make_table(rows6)
note._p.addprevious(t6._tbl)
# table6 note
for r in list(note.runs): r._element.getparent().remove(r._element)
r=note.add_run('Rows are split families at repeat 0 and fold 0. GCN is mean ± SD over three seeds. GraphSAGE is the hand-written R implementation on all splits except random, which uses the earlier 80-epoch Python GraphSAGE-style pilot (*). Matrix completion coverage (fraction of test pairs scoreable) is in parentheses; — means no scoreable pairs. LP, label propagation; NCP, network consistency projection.')
r.italic=True; r.font.name='Times New Roman'; r.font.size=Pt(8)
# Table 7 after note, before 5. Discussion
anchor5=None
for para in d.paragraphs:
 if para.text.strip()=='5. Discussion': anchor5=para; break
cap7=anchor5.insert_paragraph_before('Table 7. Content baseline versus type-matched popularity across split families.')
for r in cap7.runs: r.bold=True; r.font.name='Times New Roman'; r.font.size=Pt(9)
rows7=[['Split','Content (logistic, C=0.01)','Type-matched popularity'],
['random','0.0913','0.0938'],
['family_miRNA','0.0012','0.00087'],
['degree_matched','0.00186','0.00085'],
['disease_closure','0.1261','0.1298'],
['disease_heldout','0.0989','0.1014'],
['temporal_2019','0.0887','0.0859']]
t7=make_table(rows7)
anchor5._p.addprevious(t7._tbl)
note7=anchor5.insert_paragraph_before('Content uses the same candidate sets, target exclusion and training-only features; repeat 0 and fold 0. Content exceeds popularity under family, degree and temporal cold but not under disease-cold or random evaluation.')
for r in note7.runs: r.italic=True; r.font.name='Times New Roman'; r.font.size=Pt(8)
# 4.8 text
for para in d.paragraphs:
 if para.text.startswith('To test whether the negative graph result was specific'):
  for r in list(para.runs): r._element.getparent().remove(r._element)
  r=para.add_run('To test whether the negative graph result was specific to the hand-written GraphSAGE/MLP, we added three published baselines under the same splits, candidate sets and evaluation rules (Section 3.6), and we ran the final R GraphSAGE/MLP and the content model on all six split families. Tables 6 and 7 report the results. Four findings emerge. First, label propagation and NCP exceed popularity on the primary disease-cold split (both 0.1196 vs 0.1014) but not on the random, closure or temporal splits, and they collapse to near zero when the target ncRNA or family is cold. Second, the GCN remains below popularity on every split. Third, the GraphSAGE/MLP exceeds popularity when the ncRNA or family is cold (family 0.00166 vs 0.00087; degree 0.00217 vs 0.00085; temporal 0.0912 vs 0.0859) but not when the disease is cold or under random interpolation. Fourth, the content model shows the opposite pattern: it exceeds popularity under family, degree and temporal cold but not under disease-cold or random evaluation. Cold-start direction therefore determines which family of model wins: similarity methods exploit ontology proximity in disease-cold, while feature and graph models exploit ncRNA-level signal in ncRNA-cold. COLD-AUDIT requires both directions before a cold-start claim is accepted.')
  r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
  break
# 5.1
for para in d.paragraphs:
 if para.text.startswith('The benchmark supports five empirical conclusions'):
  for r in list(para.runs): r._element.getparent().remove(r._element)
  r=para.add_run('The benchmark supports six empirical conclusions. First, disease-cold evaluation changes the interpretation of ncRNA–disease prediction: a degree-only popularity score reaches macro MRR 0.0870, and a model must be compared with that score before it can claim biological generalization. Second, type-specific content features did not recover an advantage under disease-cold evaluation but did exceed popularity under family, degree and temporal cold. Third, warm-start matrix completion has a structural cold-disease limitation. Fourth, the fixed-budget GraphSAGE/MLP is direction-specific: it exceeded popularity when the ncRNA or family was cold but not when the disease was cold. Fifth, published similarity baselines (label propagation and NCP) exceeded popularity when the disease was cold but not when the ncRNA was cold. Sixth, a GCN did not exceed popularity on any split.')
  r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
  break
# 5.4 add direction sentence
for para in d.paragraphs:
 if para.text.startswith('The GraphSAGE/MLP is deliberately simple'):
  for r in list(para.runs): r._element.getparent().remove(r._element)
  r=para.add_run('The GraphSAGE/MLP is deliberately simple: it uses mean neighbor aggregation, a two-layer MLP decoder and a fixed budget, and it does not use edge types, disease–disease similarity edges, pathway features or pretrained node embeddings. A richer graph model could perform better. The multi-split results qualify the primary result: the same fixed-budget model exceeds popularity when the ncRNA or family is cold, so the negative disease-cold result is not a blanket verdict on graph models. The result should therefore be read as a direction-specific stress test, and the wide confidence interval means that even this model could differ from popularity by a modest amount in either direction.')
  r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
  break
# conclusions
concl=['We built a leakage-free, human-reviewed benchmark for ncRNA–disease association prediction and used it as a direction-aware cold-start stress test for trustworthy AI. The central lesson is that cold-start direction, not model class, decides the baseline: content features and the GraphSAGE/MLP exceeded popularity when the ncRNA or family was cold, while label propagation and NCP exceeded popularity when only the disease was cold; warm-start matrix completion had no cold-disease path, and a GCN did not exceed popularity.',
'The protocol, audits, per-disease predictions and code are released as a reusable evaluation resource. The results are not a reason to abandon ncRNA–disease prediction; they are a reason to report the cold-start direction and the coverage at which a claim is made. The next useful step is a model that outperforms popularity in both directions, not another random-split AUC. The same COLD-AUDIT framework can be extended to other sparse biomedical graphs where disease identity, popularity and vocabulary coverage threaten trustworthy AI claims.']
idx=next(i for i,para in enumerate(d.paragraphs) if para.text.startswith('We built a leakage-free, human-reviewed benchmark'))
for off,text in enumerate(concl):
 para=d.paragraphs[idx+off]
 for r in list(para.runs): r._element.getparent().remove(r._element)
 r=para.add_run(text); r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
# limitations paragraph
for para in d.paragraphs:
 if para.text.startswith('Baseline scope. The six-split LP/NCP/popularity/matrix comparison'):
  for r in list(para.runs): r._element.getparent().remove(r._element)
  r=para.add_run('Baseline scope. The six-split comparison uses repeat 0 and fold 0; all six GCN rows are three-seed means. The GraphSAGE/MLP R implementation ran on five splits (family, degree, closure, disease, temporal) with one seed; the random-split GraphSAGE entry uses the earlier 80-epoch Python pilot. The GCN DOID rows and the two additional temporal splits are single-seed. NCP is the domain-specific published baseline, adapted to all three ncRNA types; it is not claimed to be state-of-the-art. LP and NCP use disease ontology and name similarity, so their disease-cold advantage is an ontology-proximity result, not a general predictive claim. Content results are single-repeat, type-agnostic logistic models at C=0.01.')
  r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
  break
d.save(p)
print('saved')
