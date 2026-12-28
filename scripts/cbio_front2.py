# -*- coding: utf-8 -*-
from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path(__file__).resolve().parents[1]
# main conclusion singular
p=ROOT/'submission_cbio/CurrentBioinformatics_Manuscript.docx'; d=Document(p)
for q in d.paragraphs:
 if q.text.strip()=='6. Conclusions':
  for r in list(q.runs): r._element.getparent().remove(r._element)
  q.add_run('6. Conclusion')
  break
d.save(p)
# title page counts
p=ROOT/'submission_cbio/CurrentBioinformatics_Title_Page.docx'; d=Document(p)
for q in d.paragraphs:
 for r in q.runs:
  if 'Abstract:' in r.text: r.text='Abstract: 186 words | Main text: 5,958 words | Figures: 6 | Tables: 7 | References: 75'
d.save(p)
# cover title/journal/sentences
p=ROOT/'submission_cbio/CurrentBioinformatics_Cover_Letter.docx'; d=Document(p)
for q in d.paragraphs:
 if q.text.startswith('Editorial Office'):
  for r in list(q.runs):
   if 'BioSystems' in r.text: r.text=r.text.replace('BioSystems','Current Bioinformatics')
 if q.text.startswith('We submit our manuscript'):
  for r in list(q.runs):
   if 'Cold-start generalization in ncRNA–disease association prediction: a leakage-free evaluation protocol, a popularity baseline and a fixed-budget graph stress test' in r.text:
    r.text=r.text.replace('Cold-start generalization in ncRNA–disease association prediction: a leakage-free evaluation protocol, a popularity baseline and a fixed-budget graph stress test','Cold-Start Generalization in ncRNA–Disease Prediction: A Leakage-Free, Chance-Aware Benchmark')
 if q.text.startswith('We submit via the subscription route'):
  new='We submit via the standard subscription route and do not request Gold Open Access. The manuscript is 5,958 words with 75 references, 6 figures and 7 tables. The work fits Current Bioinformatics because it evaluates computational prediction of ncRNA–disease associations under leakage-free, chance-aware splits. The code is public at https://github.com/msks2016/ncRNA-coldstart-benchmark and the benchmark archive is available at https://doi.org/10.5281/zenodo.24195104.'
  for r in list(q.runs): r._element.getparent().remove(r._element)
  r=q.add_run(new); r.font.name='Times New Roman'; r.font.size=Pt(11)
 if q.text.startswith('The manuscript is not under consideration'):
  new='The manuscript is not under consideration elsewhere; all authors approve the submission; the authors declare no competing interests. We would be grateful if you would consider this work for Current Bioinformatics.'
  for r in list(q.runs): r._element.getparent().remove(r._element)
  r=q.add_run(new); r.font.name='Times New Roman'; r.font.size=Pt(11)
d.save(p)
print('front2')
