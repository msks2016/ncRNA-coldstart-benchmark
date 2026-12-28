from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'submission_biosystems/BioSystems_Manuscript.docx'; d=Document(p)
# Move baseline paragraph from 3.5 to 3.6
ps=d.paragraphs
base=next((q for q in ps if q.text.startswith('To test whether the negative graph result is specific')),None)
head=next((q for q in ps if q.text.strip()=='3.6 Published label-propagation and GCN baselines'),None)
if base is not None and head is not None:
    base._element.getparent().remove(base._element); head._p.addnext(base._p)
# Add data availability before Supplementary Information if absent
if not any(q.text.strip()=='Data Availability' for q in d.paragraphs):
    supp=next(q for q in d.paragraphs if q.text.strip()=='Supplementary Information')
    h=d.add_paragraph('Data Availability'); supp._p.addprevious(h._p)
    t=d.add_paragraph('The benchmark archive is available at the Zenodo concept DOI https://doi.org/10.5281/zenodo.24195104 and the code is available at https://github.com/msks2016/ncRNA-coldstart-benchmark. Raw HMDD, LncRNADisease, CircR2Disease, miRBase and GENCODE data are not redistributed; only identifiers, derived tables and hashes are released where licences permit.'); supp._p.addprevious(t._p)
    for x in [h,t]:
        for r in x.runs: r.font.name='Times New Roman'; r.font.size=Pt(12)
# Fix six curated resources
for q in d.paragraphs:
    if 'six curated' in q.text:
        for r in list(q.runs): r._element.getparent().remove(r._element)
        r=q.add_run(q.text.replace('six curated ncRNA–disease resources','three curated association resources (HMDD, LncRNADisease and CircR2Disease), together with MeSH/DOID layers and miRBase/GENCODE/HGNC annotations')); r.font.name='Times New Roman'; r.font.size=Pt(12)
# Add split-specific chance sentence to methods
for q in d.paragraphs:
    if q.text.startswith('Random-ranking MRR is computed analytically'):
        for r in list(q.runs): r._element.getparent().remove(r._element)
        r=q.add_run(q.text+' Split-specific analytic chance levels were 0.0053–0.0055 (Table 6); family_miRNA and degree_matched fell below chance for every model.'); r.font.name='Times New Roman'; r.font.size=Pt(12)
        break
d.save(p); print('structural')
