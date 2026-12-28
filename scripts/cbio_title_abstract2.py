# -*- coding: utf-8 -*-
from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path(__file__).resolve().parents[1]
TITLE='Cold-Start Generalization in ncRNA–Disease Prediction: A Leakage-Free, Chance-Aware Benchmark'
blocks=[
('Objective:', 'To develop a coverage-aware, ontology-tiered, leakage-free evaluation protocol for disease-cold ncRNA–disease prediction and apply it to a harmonized benchmark.'),
('Methods:', 'The benchmark uses HMDD v4.0, LncRNADisease v3.0, CircR2Disease v2.0, MeSH and DOID: 44,273 unique pairs and 2,723 reviewed disease strings. Eleven audited split families passed leakage, ontology-closure, temporal, family and tier-bypass checks. We compared type-matched popularity, label propagation, per-type NCP, GCN, GraphSAGE/MLP, type-specific content and matrix completion.'),
('Results:', 'Popularity reached macro MRR 0.0938 on a warm test and 0.0870 under disease-cold evaluation. Analytic chance was 0.0053–0.0055 per split; family and degree splits were below chance for every model (0.0009–0.0032) and are uninformative. In temporal cold, content and GraphSAGE/MLP exceeded popularity; GraphSAGE/MLP was below popularity under disease-cold evaluation (0.0945 vs 0.1014; difference −0.0087, 95% CI −0.0142 to −0.0036). Label propagation (0.1196) and NCP (0.1175) exceeded popularity only in disease-cold. Matrix completion scored none of 5,580 disease-cold pairs and had 0% family/degree coverage; GCN did not exceed popularity.'),
('Discussion:', 'Disease-cold and temporal-cold splits are informative; family and degree splits are degenerate because target ncRNAs are unseen.'),
('Conclusion:', 'COLD-AUDIT makes cold-start claims testable in both directions and reusable.')]
print('total',sum(len(a)+len(b.split()) for a,b in blocks))
p=ROOT/'submission_cbio/CurrentBioinformatics_Manuscript.docx'; d=Document(p)
for q in d.paragraphs:
 if q.text.startswith('Cold-start generalization in ncRNA–disease association prediction'):
  for r in list(q.runs): r._element.getparent().remove(r._element)
  r=q.add_run(TITLE); r.bold=True; r.font.name='Times New Roman'; r.font.size=Pt(12)
  break
ps=d.paragraphs; ai=next(i for i,q in enumerate(ps) if q.text.strip()=='Abstract')
start=ai+1; end=next(i for i,q in enumerate(ps) if q.text.startswith('Keywords:'))
for q in list(ps[start:end]): q._element.getparent().remove(q._element)
kw=next(q for q in d.paragraphs if q.text.startswith('Keywords:'))
for lab,txt in blocks:
 new=d.add_paragraph(); kw._p.addprevious(new._p)
 r=new.add_run(lab+' '); r.bold=True; r.font.name='Times New Roman'; r.font.size=Pt(10)
 r2=new.add_run(txt); r2.font.name='Times New Roman'; r2.font.size=Pt(10)
d.save(p); print('saved')
