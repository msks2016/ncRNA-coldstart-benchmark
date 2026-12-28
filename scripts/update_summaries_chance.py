# -*- coding: utf-8 -*-
from pathlib import Path
from docx import Document
from docx.shared import Pt
import re
ROOT=Path(__file__).resolve().parents[1]
# counts
main=Document(ROOT/'submission_biosystems/BioSystems_Manuscript.docx')
ps=[p.text for p in main.paragraphs]
ai=ps.index('Abstract'); ab=sum(len(ps[ai+j].split()) for j in range(1,2))
# abstract is now single paragraph
ab=len(ps[ai+1].split())
words=len(' '.join(ps).split())
print('abstract',ab,'words',words)
# title page counts
p=ROOT/'submission_biosystems/BioSystems_Title_Page.docx'; d=Document(p)
for q in d.paragraphs:
 for r in q.runs:
  if 'Abstract:' in r.text: r.text=re.sub(r'Abstract: [0-9]+ words','Abstract: %d words'%ab,r.text)
  if 'Main text:' in r.text: r.text=re.sub(r'Main text: [0-9,]+ words','Main text: {:,} words'.format(words),r.text)
d.save(p)
# cover
p=ROOT/'submission_biosystems/BioSystems_Cover_Letter.docx'; d=Document(p)
for q in d.paragraphs:
 if q.text.startswith('The results are direction-specific'):
  new=('The results are deliberately cautious. A degree-only popularity baseline is strong. Analytic chance MRR was 0.0053–0.0055 per split. In family_miRNA and degree_matched every model, including popularity, was below chance (MRR 0.0009–0.0032); these splits are uninformative for model ranking. In temporal cold, type-specific content and GraphSAGE/MLP exceeded popularity; GraphSAGE/MLP was significantly below popularity under disease-cold evaluation (fold/seed mean 0.0945 versus 0.1014; difference −0.0087, 95% CI −0.0142 to −0.0036). Label propagation and NCP exceeded popularity only when the disease was cold; matrix completion had 0% coverage in family, degree, closure and disease-cold; and a GCN did not exceed popularity. We do not claim a new predictor or state-of-the-art performance. We claim a reusable evaluation protocol that makes cold-start claims testable in both directions.')
  for r in list(q.runs): r._element.getparent().remove(r._element)
  r=q.add_run(new); r.font.name='Times New Roman'; r.font.size=Pt(11)
d.save(p)
# highlights
p=ROOT/'submission_biosystems/BioSystems_Highlights.docx'; d=Document(p)
items=['COLD-AUDIT: coverage-aware, ontology-tiered, leakage-free evaluation protocol.','Chance-aware cold start: 0.0053–0.0055; family/degree below chance.','GraphSAGE beats popularity in temporal cold, not disease-cold.','Content beats popularity in temporal/random; LP/NCP win disease-cold.','Full grid: 3 seeds, repeats, folds; 62 references, 7 tables.']
for i,q in enumerate(d.paragraphs):
 if i==0: continue
 if i-1 < len(items):
  for r in list(q.runs): r._element.getparent().remove(r._element)
  r=q.add_run(items[i-1]); r.font.name='Times New Roman'; r.font.size=Pt(12)
d.save(p)
print('front updated')
