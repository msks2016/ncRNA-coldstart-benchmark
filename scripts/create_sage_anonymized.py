from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path(__file__).resolve().parents[1]
src=ROOT/'submission_jcb/JCB_Manuscript.docx'; out=ROOT/'submission_jcb/JCB_Manuscript_Anonymized.docx'
d=Document(src)
# remove top author block: paragraphs 1-4 (author, affiliations, corresponding)
for q in list(d.paragraphs[1:5]):
    q._element.getparent().remove(q._element)
# remove declarations from Acknowledgements through before Supplementary Information
ps=d.paragraphs
start=next((i for i,q in enumerate(ps) if q.text.strip()=='Acknowledgements'),None)
end=next((i for i,q in enumerate(ps) if q.text.strip()=='Supplementary Information'),None)
print('declaration range',start,end)
if start is not None and end is not None:
    for q in list(d.paragraphs[start:end]):
        q._element.getparent().remove(q._element)
# double spacing and 12 pt for all paragraphs; table cells too
for q in d.paragraphs:
    q.paragraph_format.line_spacing=2.0
    q.paragraph_format.space_before=Pt(0)
    q.paragraph_format.space_after=Pt(0)
    for r in q.runs:
        r.font.name='Times New Roman'
        r.font.size=Pt(12)
for t in d.tables:
    for row in t.rows:
        for cell in row.cells:
            for q in cell.paragraphs:
                q.paragraph_format.line_spacing=1.0
                q.paragraph_format.space_before=Pt(0)
                q.paragraph_format.space_after=Pt(0)
                for r in q.runs:
                    r.font.name='Times New Roman'
                    r.font.size=Pt(12)
d.save(out); print('saved',out)
