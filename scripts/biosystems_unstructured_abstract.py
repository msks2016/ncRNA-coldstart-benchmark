from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path(__file__).resolve().parents[1]
for fn in ['BioSystems_Manuscript.docx','BioSystems_Manuscript_AuthorVersion.docx']:
 p=ROOT/'submission_biosystems'/fn; d=Document(p)
 ps=d.paragraphs; ai=next(i for i,q in enumerate(ps) if q.text.strip()=='Abstract')
 # collect four structured paragraphs
 block=[]; i=ai+1
 while i<len(ps) and not ps[i].text.startswith('Keywords:'):
  if ps[i].text.strip(): block.append(ps[i].text.strip())
  i+=1
 text=' '.join(x.replace('Background: ','').replace('Methods: ','').replace('Results: ','').replace('Conclusions: ','') for x in block)
 # replace first block paragraph, delete others
 first=ps[ai+1]
 for r in list(first.runs): r._element.getparent().remove(r._element)
 r=first.add_run(text); r.font.name='Times New Roman'; r.font.size=Pt(12)
 for q in ps[ai+2: ai+1+len(block)]:
  q._element.getparent().remove(q._element)
 d.save(p); print(fn,'abstract words',len(text.split()))
