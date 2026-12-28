# -*- coding: utf-8 -*-
from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path(__file__).resolve().parents[1]
TITLE='Cold-Start Generalization in ncRNA–Disease Prediction: A Leakage-Free, Chance-Aware Benchmark'
RUN='COLD-AUDIT: Chance-Aware Cold-Start Benchmark'
abs_blocks=[
('Objective:', 'To develop a coverage-aware, ontology-tiered, leakage-free evaluation protocol for disease-cold ncRNA–disease prediction and apply it to a harmonized benchmark.'),
('Methods:', 'The benchmark is built from HMDD v4.0, LncRNADisease v3.0, CircR2Disease v2.0, DOID and MeSH, comprising 44,273 unique ncRNA–disease pairs and 2,723 manually reviewed disease strings. MeSH is primary; DOID, covering 64.5% of distinct strings and 89.4% of records, is a sensitivity layer. Eleven audited split families passed leakage, ontology-closure, temporal, family and tier-bypass checks. We compared type-matched popularity, label propagation, per-type NCP, GCN, GraphSAGE/MLP, type-specific content and matrix completion.'),
('Results:', 'A degree-only popularity baseline reached macro MRR 0.0938 on a common warm test and 0.0870 under disease-cold evaluation. Analytic chance was 0.0053–0.0055 per split. In family and degree splits every model, including popularity, was below chance (MRR 0.0009–0.0032), so these splits are uninformative for model ranking. In temporal cold, content and GraphSAGE/MLP exceeded popularity; GraphSAGE/MLP was at or below popularity under disease-cold evaluation (fold/seed mean 0.0945 vs 0.1014; difference −0.0087, 95% CI −0.0142 to −0.0036). Label propagation (0.1196) and NCP (0.1175) exceeded popularity on the primary disease-cold split but collapsed when the target ncRNA was unseen. Matrix completion scored none of 5,580 disease-cold pairs and had 0% coverage in family/degree; GCN did not exceed popularity.'),
('Discussion:', 'The informative contrasts are disease-cold, where ontology-based similarity wins, and temporal cold, where ncRNA features win; family and degree splits are degenerate because target ncRNAs are unseen.'),
('Conclusion:', 'COLD-AUDIT makes cold-start claims testable in both directions and reusable.')]
# main
p=ROOT/'submission_cbio/CurrentBioinformatics_Manuscript.docx'; d=Document(p)
for q in d.paragraphs:
 if q.text.startswith('Cold-start generalization in ncRNA–disease association prediction'):
  for r in list(q.runs): r._element.getparent().remove(r._element)
  r=q.add_run(TITLE); r.bold=True; r.font.name='Times New Roman'; r.font.size=Pt(12)
  break
ps=d.paragraphs; ai=next(i for i,q in enumerate(ps) if q.text.strip()=='Abstract')
# remove old abstract paragraph(s) until Keywords
start=ai+1; end=next(i for i,q in enumerate(ps) if q.text.startswith('Keywords:'))
for q in list(ps[start:end]): q._element.getparent().remove(q._element)
# insert blocks before Keywords
kw=next(q for q in d.paragraphs if q.text.startswith('Keywords:'))
for lab,txt in abs_blocks:
 new=d.add_paragraph(); kw._p.addprevious(new._p)
 r=new.add_run(lab+' '); r.bold=True; r.font.name='Times New Roman'; r.font.size=Pt(10)
 r2=new.add_run(txt); r2.font.name='Times New Roman'; r2.font.size=Pt(10)
# title page
tp=ROOT/'submission_cbio/CurrentBioinformatics_Title_Page.docx'; dt=Document(tp)
for q in dt.paragraphs:
 if q.text.strip()=='BioSystems':
  for r in list(q.runs): r._element.getparent().remove(r._element)
  q.add_run('Current Bioinformatics')
 if q.text.startswith('Cold-start generalization'):
  for r in list(q.runs): r._element.getparent().remove(r._element)
  q.add_run(TITLE)
# add running title after journal line if missing
if not any(q.text.startswith('Running title:') for q in dt.paragraphs):
 journal=next(q for q in dt.paragraphs if q.text.strip()=='Current Bioinformatics')
 new=dt.add_paragraph('Running title: '+RUN); journal._p.addnext(new._p)
 for r in new.runs: r.font.name='Times New Roman'; r.font.size=Pt(9)
# add fax after phone if missing
if not any(q.text.startswith('Fax:') for q in dt.paragraphs):
 phone=next(q for q in dt.paragraphs if q.text.startswith('Phone:'))
 new=dt.add_paragraph('Fax: Not available'); phone._p.addnext(new._p)
 for r in new.runs: r.font.name='Times New Roman'; r.font.size=Pt(9)
dt.save(tp)
print('title/abstract',sum(len(a)+len(b.split()) for a,b in abs_blocks))
