from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'submission_biosystems/BioSystems_Manuscript.docx'; d=Document(p)
chance={'random':'0.0053','family_miRNA':'0.0055','degree_matched':'0.0053','disease_closure':'0.0053','disease_heldout':'0.0053','temporal_2019':'0.0054'}
matrix={'random':'0.0560 (82.4%)','family_miRNA':'— (0%)','degree_matched':'— (0%)','disease_closure':'— (0%)','disease_heldout':'— (0%)','temporal_2019':'0.0483 (38.4%)'}
# Table 6 is index 5
for ti in [5,6]:
    t=d.tables[ti]
    # identify header
    header=[c.text for c in t.rows[0].cells]
    if ti==5:
        t.rows[0].cells[-1].text='Matrix completion (rank-32)'
    # add chance column at end
    t.add_column(Inches(0.8))
    t.rows[0].cells[-1].text='Chance MRR'
    for row in t.rows[1:]:
        s=row.cells[0].text.strip()
        row.cells[-1].text=chance.get(s,'')
    if ti==5:
        for row in t.rows[1:]:
            s=row.cells[0].text.strip(); row.cells[6].text=matrix.get(s,'')
# notes
for q in d.paragraphs:
    if q.text.startswith('Rows are split families at repeat 0.'):
        for r in list(q.runs): r._element.getparent().remove(r._element)
        r=q.add_run('Rows are split families at repeat 0. GCN is mean ± SD over three seeds. GraphSAGE is the hand-written R implementation: disease_heldout and family_miRNA are aggregated over 5 folds × 3 seeds (15 runs) and the other four splits over 3 seeds. Matrix completion entries are rank-32; coverage is in parentheses; — means no scoreable pairs. The final column is the analytic chance MRR under the same candidate sets. In family_miRNA and degree_matched every model, including popularity, is below chance; these splits are not used to support a cold-start claim. LP, label propagation; NCP, network consistency projection.')
        r.italic=True; r.font.name='Times New Roman'; r.font.size=Pt(8)
        break
for q in d.paragraphs:
    if q.text.startswith('Content is the type-specific logistic baseline'):
        for r in list(q.runs): r._element.getparent().remove(r._element)
        r=q.add_run('Content is the type-specific logistic baseline (C=0.01) combined per disease across miRNA, lncRNA and circRNA. Values are mean ± SD over repeats 0–2 and, for disease_heldout and family_miRNA, folds 1–4; temporal_2019 has a single repeat. The final column is the analytic chance MRR. Content exceeds popularity in temporal_2019 and random, is at parity on disease-cold, and is below popularity on disease closure; family_miRNA and degree_matched are below chance for all models.')
        r.italic=True; r.font.name='Times New Roman'; r.font.size=Pt(8)
        break
d.save(p); print('tables updated')
