from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path(__file__).resolve().parents[1]
# Title page
p=ROOT/'submission_biosystems/BioSystems_Title_Page.docx'; d=Document(p)
for q in d.paragraphs:
    if q.text.strip()=='Journal of Computational Biology':
        for r in list(q.runs): r._element.getparent().remove(r._element)
        q.add_run('BioSystems')
    if q.text.startswith('Statements and Declarations'):
        for r in list(q.runs): r._element.getparent().remove(r._element)
        q.add_run('Declarations')
    if q.text.startswith('Declaration of conflicting interest'):
        for r in list(q.runs): r._element.getparent().remove(r._element)
        q.add_run('Declaration of competing interest')
for q in d.paragraphs:
    for r in q.runs:
        if 'Abstract:' in r.text: r.text=r.text.replace('Abstract: 205 words','Abstract: 201 words')
d.save(p); print('title')
# Cover
p=ROOT/'submission_biosystems/BioSystems_Cover_Letter.docx'; d=Document(p)
for q in d.paragraphs:
    if q.text.strip()=='Journal of Computational Biology':
        for r in list(q.runs): r._element.getparent().remove(r._element)
        q.add_run('BioSystems')
    if q.text.startswith('Because the manuscript reports 11 split families'):
        new='We submit via the subscription route and request no open-access APC. The manuscript contains 7,926 main-text words, 6 figures, 7 tables and 62 references. BioSystems has recently published lncRNA–disease association prediction (Liu et al., 2026, doi:10.1016/j.biosystems.2026.105938); our benchmark evaluates that exact prediction problem. The code is public at https://github.com/msks2016/ncRNA-coldstart-benchmark and the benchmark archive is available at https://doi.org/10.5281/zenodo.24195104.'
        for r in list(q.runs): r._element.getparent().remove(r._element)
        r=q.add_run(new); r.font.name='Times New Roman'; r.font.size=Pt(11)
    if q.text.startswith('The manuscript is not under consideration'):
        new='The manuscript is not under consideration elsewhere; all authors approve the submission; the authors declare no competing interests. We would be grateful if you would consider this work for BioSystems.'
        for r in list(q.runs): r._element.getparent().remove(r._element)
        r=q.add_run(new); r.font.name='Times New Roman'; r.font.size=Pt(11)
d.save(p); print('cover')
