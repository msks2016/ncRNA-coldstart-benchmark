from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'submission_jcb/JCB_Manuscript.docx'; d=Document(p)
paras=[
'Background: Trustworthy artificial intelligence for biomedical discovery requires evaluation that separates genuine generalization from memorization, leakage and popularity bias. We present COLD-AUDIT, a coverage-aware, ontology-tiered, leakage-free protocol for disease-cold evaluation, and apply it to ncRNA–disease association prediction.',
'Methods: The benchmark is built from HMDD v4.0, LncRNADisease v3.0, CircR2Disease v2.0, DOID and MeSH, comprising 44,273 unique ncRNA–disease pairs and 2,723 manually reviewed disease strings. MeSH is primary; DOID, covering 64.5% of distinct strings and 89.4% of records, is a sensitivity layer. Eleven audited split families passed leakage, ontology-closure, temporal, family and tier-bypass checks. We compared type-matched popularity, label propagation, per-type NCP, GCN, GraphSAGE/MLP, type-specific content and matrix completion.',
'Results: A degree-only popularity baseline reached macro MRR 0.0938 on a common warm test and 0.0870 under disease-cold evaluation. Type-specific content and GraphSAGE/MLP exceeded popularity under family, degree and temporal cold, but were at or below popularity under disease-cold evaluation (GraphSAGE fold/seed mean 0.0945 vs 0.1014; difference −0.0087, 95% CI −0.0142 to −0.0036). Label propagation (0.1196) and NCP (0.1175) exceeded popularity on the primary disease-cold split but collapsed when the target ncRNA was unseen. Matrix completion scored none of 5,580 disease-cold pairs; GCN did not exceed popularity.',
'Conclusions: COLD-AUDIT makes cold-start claims testable in both directions and reusable.'
]
# find Abstract heading
ai=next(i for i,q in enumerate(d.paragraphs) if q.text.strip()=='Abstract')
old=d.paragraphs[ai+1]
for r in list(old.runs): r._element.getparent().remove(r._element)
r=old.add_run(paras[0]); r.font.name='Times New Roman'; r.font.size=Pt(10); r.bold=False
anchor=old
for text in paras[1:]:
    new=d.add_paragraph()
    anchor._p.addnext(new._p); anchor=new
    r=new.add_run(text); r.font.name='Times New Roman'; r.font.size=Pt(10)
d.save(p)
print('structured')
