from docx import Document
from docx.shared import Pt
p='submission_cbio/CurrentBioinformatics_Manuscript.docx'; d=Document(p)
for q in d.paragraphs:
 if q.text.startswith('We evaluated the hand-written GraphSAGE/MLP'):
  old='The interval excludes zero, so the model was significantly below popularity under disease-cold evaluation, and the pre-specified gate was not met.'
  new='The interval excludes zero, so the model was below popularity and the pre-specified gate was not met. The 15 runs are five disease-disjoint folds crossed with three seeds; a disease-level bootstrap over 269 diseases gave a mean difference of −0.0080 (95% CI −0.0128 to −0.0035), also excluding zero.'
  t=q.text.replace(old,new)
  if t!=q.text:
   for r in list(q.runs): r._element.getparent().remove(r._element)
   r=q.add_run(t); r.font.name='Times New Roman'; r.font.size=Pt(10)
  break
d.save(p)
# supplement details
p='submission_cbio/CurrentBioinformatics_Supplementary_Details.docx'; d=Document(p)
for q in d.paragraphs:
 t=q.text
 t=t.replace('Supplementary details removed from the main text for length','Supplementary details: related work, additional discussion, reproducibility and statistical analysis')
 t=t.replace('Section 3.13','Section 2.11')
 if t.strip()=='3.13 Reproducibility and reporting': t='S3. Reproducibility and reporting'
 if t.strip()=='Statistical analysis (moved from main text)': t='S4. Statistical analysis'
 if t.strip()=='2.12 Statistical analysis': continue
 if t.strip()=='2. Related work': t='S1. Related work'
 if t!=q.text:
  for r in list(q.runs): r._element.getparent().remove(r._element)
  r=q.add_run(t); r.font.name='Times New Roman'
# remove duplicate 2.12 heading if still
for q in list(d.paragraphs):
 if q.text.strip()=='2.12 Statistical analysis': q._element.getparent().remove(q._element)
d.save(p); print('sensitivity/supp')
