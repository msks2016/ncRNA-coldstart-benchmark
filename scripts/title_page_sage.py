from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'submission_jcb/JCB_Title_Page.docx'; d=Document(p)
def set_text(q,text,bold=False,size=9):
    for r in list(q.runs): r._element.getparent().remove(r._element)
    r=q.add_run(text); r.font.name='Times New Roman'; r.font.size=Pt(size); r.bold=bold
def find(prefix):
    return next((q for q in d.paragraphs if q.text.strip().startswith(prefix)),None)
# basic fields
q=find('Article type:'); set_text(q,'Article type: Research Article')
# phone after corresponding
q=find('* Corresponding author:')
if q and not any(x.text.startswith('Phone:') for x in d.paragraphs):
    new=d.add_paragraph('Phone: available from the corresponding author on reasonable request.'); q._p.addnext(new._p)
    for r in new.runs: r.font.name='Times New Roman'; r.font.size=Pt(9)
# headings
q=find('CRediT authorship contribution statement'); set_text(q,'Author Contributions')
q=find('Competing Interests'); set_text(q,'Declaration of conflicting interest')
# statements heading before Funding
q=find('Funding')
if q and not any(x.text.strip()=='Statements and Declarations' for x in d.paragraphs):
    new=d.add_paragraph('Statements and Declarations'); q._p.addprevious(new._p)
    for r in new.runs: r.font.name='Times New Roman'; r.font.size=Pt(9); r.bold=True
# ethics before declaration
q=find('Declaration of conflicting interest')
if q and not any(x.text.startswith('Ethical considerations') for x in d.paragraphs):
    items=[('Ethical considerations',True),('Not applicable. This study used only publicly available, de-identified data; no human participants, human data or human tissue were involved.',False),('Consent to participate',True),('Not applicable.',False),('Consent for publication',True),('Not applicable.',False)]
    for text,bold in items:
        new=d.add_paragraph(text); q._p.addprevious(new._p)
        for r in new.runs: r.font.name='Times New Roman'; r.font.size=Pt(9); r.bold=bold
# data availability
q=find('The benchmark archive')
if q:
    set_text(q,'The benchmark archive is available at the Zenodo concept DOI https://doi.org/10.5281/zenodo.24195104 and the code is available at https://github.com/msks2016/ncRNA-coldstart-benchmark. Raw HMDD, LncRNADisease, CircR2Disease, miRBase and GENCODE data are not redistributed; only identifiers, derived tables and hashes are released where licences permit.')
# AI disclosure before Data Availability if missing
q=find('Data Availability')
if q and not any(x.text.strip()=='Generative AI and AI-Assisted Technologies' for x in d.paragraphs):
    h=d.add_paragraph('Generative AI and AI-Assisted Technologies'); q._p.addprevious(h._p)
    t=d.add_paragraph('During the preparation of this work the authors used DeepSeek and Claude AI to assist with debugging code, correcting grammatical errors, and refining the language. After using these tools, the authors reviewed and edited the content as needed and take full responsibility for the content of the publication.'); q._p.addprevious(t._p)
    for x in [h,t]:
        for r in x.runs: r.font.name='Times New Roman'; r.font.size=Pt(9)
d.save(p); print('done')
