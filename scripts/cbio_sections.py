# -*- coding: utf-8 -*-
from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'submission_cbio/CurrentBioinformatics_Manuscript.docx'; d=Document(p)
# move 2.12 statistical analysis to supplement
ps=d.paragraphs
start=next((i for i,q in enumerate(ps) if q.text.strip().startswith('2.12 ')),None)
end=next((i for i,q in enumerate(ps) if q.text.strip()=='3. Results'),None)
if start is not None and end is not None:
    sup_path=ROOT/'submission_cbio/CurrentBioinformatics_Supplementary_Details.docx'
    if sup_path.exists():
        sd=Document(sup_path); sd.add_paragraph('Statistical analysis (moved from main text)');
        for q in ps[start:end]: sd.add_paragraph(q.text)
        sd.save(sup_path)
    for q in list(ps[start:end]): q._element.getparent().remove(q._element)
# fix 3.7 heading duplicate
for q in d.paragraphs:
    if q.text.strip().startswith('3.7 A fixed-budget'):
        for r in list(q.runs): r._element.getparent().remove(r._element)
        q.add_run('3.7 A fixed-budget GraphSAGE/MLP does not exceed popularity')
        for r in q.runs: r.font.name='Times New Roman'; r.font.size=Pt(10)
        break
# required sections before Supplementary Information
sections=[
('List of Abbreviations','ceRNA, competing endogenous RNA; COLD-AUDIT, coverage-aware, ontology-tiered, leakage-free disease-cold audit; DOID, Human Disease Ontology; GCN, graph convolutional network; LP, label propagation; MeSH, Medical Subject Headings; MRR, mean reciprocal rank; NCP, network consistency projection; ncRNA, non-coding RNA.'),
('Consent for Publication','Not applicable.'),
('Availability of Data and Materials','The benchmark archive is available at the Zenodo concept DOI https://doi.org/10.5281/zenodo.24195104 and the code is available at https://github.com/msks2016/ncRNA-coldstart-benchmark. Raw HMDD, LncRNADisease, CircR2Disease, miRBase and GENCODE data are not redistributed; identifiers, derived tables and hashes are released where licences permit.'),
('Funding','This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.'),
('Conflict of Interest','The authors confirm that there is no conflict of interest related to this manuscript.'),
('Acknowledgements','We thank Moinul Islam for performing the second coding. We also thank Emdadul Haque, Refat Ferdous, Rean Khan and Abeed Ahmed for their assistance in reading full texts, extracting signature coefficients and verifying the reporting-complete checklist.'),
('Author Contributions','Mohammad Shahinur Karim: Conceptualization, Data curation, Formal analysis, Investigation, Methodology, Software, Validation, Visualization, Writing – original draft. Zhongliang Ma: Supervision, Writing – review & editing. Yanli Li: Validation, Writing – review & editing. Qiyue Song: Validation, Writing – review & editing.'),
('Ethics Approval and Consent to Participate','Not applicable. This study used only publicly available, de-identified data and no human participants.'),
('Human and Animal Rights','Not applicable.'),
('Declaration of Generative AI and AI-Assisted Technologies','During the preparation of this work the authors used DeepSeek and Claude AI to assist with debugging code, correcting grammatical errors and refining the language. After using these tools, the authors reviewed and edited the content as needed and take full responsibility for the content of the publication.')]
# ensure no existing Data Availability
for q in list(d.paragraphs):
    if q.text.strip() in ['Data Availability','Availability of Data and Materials']:
        q._element.getparent().remove(q._element)
# insert sections before Supplementary Information
supp=next(q for q in d.paragraphs if q.text.strip()=='Supplementary Information')
for head,text in sections:
    h=d.add_paragraph(head); supp._p.addprevious(h._p)
    t=d.add_paragraph(text); supp._p.addprevious(t._p)
    for x in [h,t]:
        for r in x.runs: r.font.name='Times New Roman'; r.font.size=Pt(10)
# set all paragraphs and table cells 10pt, single spacing
for q in d.paragraphs:
    q.paragraph_format.line_spacing=1.0
    q.paragraph_format.space_before=Pt(0); q.paragraph_format.space_after=Pt(0)
    for r in q.runs:
        r.font.name='Times New Roman'; r.font.size=Pt(10)
for t in d.tables:
    for row in t.rows:
        for cell in row.cells:
            for q in cell.paragraphs:
                for r in q.runs:
                    r.font.name='Times New Roman'; r.font.size=Pt(10)
d.save(p); print('sections done')
