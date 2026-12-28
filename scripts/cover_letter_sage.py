from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'submission_jcb/JCB_Cover_Letter.docx'; d=Document(p)
paras=[p.text for p in d.paragraphs]
# Replace whole body after 'Dear Professor Singh,'
start=next(i for i,t in enumerate(paras) if t.startswith('Dear'))
# remove paragraphs from start+1 to before Sincerely
end=next(i for i,t in enumerate(paras) if t.strip().startswith('Sincerely'))
for q in list(d.paragraphs[start+1:end]):
    q._element.getparent().remove(q._element)
new_texts=[
'We submit our manuscript, “Cold-start generalization in ncRNA–disease association prediction: a leakage-free evaluation protocol, a popularity baseline and a fixed-budget graph stress test”, for consideration as a Research Article.',
'We formalized COLD-AUDIT, a coverage-aware, ontology-tiered, leakage-free evaluation protocol, and applied it to a harmonized disease-cold benchmark built from HMDD v4.0, LncRNADisease v3.0, CircR2Disease v2.0, MeSH and DOID. The benchmark contains 44,273 unique ncRNA–disease pairs, 2,723 manually reviewed disease strings and 11 audited split families. We compared type-matched popularity with label propagation, per-type network consistency projection, GCN, GraphSAGE/MLP, type-specific content and matrix completion across seeds, repeats and folds.',
'The results are direction-specific. A degree-only popularity baseline is strong. The fixed-budget GraphSAGE/MLP exceeds popularity in the ncRNA-cold directions (family, degree, temporal) but is significantly below popularity under disease-cold evaluation (fold/seed mean 0.0945 versus 0.1014; difference −0.0087, 95% CI −0.0142 to −0.0036); the content model exceeds popularity in the ncRNA-cold directions and is at parity on disease-cold; label propagation and NCP exceed popularity only when the disease is cold; warm-start matrix completion has no cold-disease path; and a GCN does not exceed popularity. We do not claim a new predictor or state-of-the-art performance. We claim a reusable evaluation protocol that makes cold-start claims testable in both directions.',
'Because the manuscript reports 11 split families and seven baseline families, its main text is 7,926 words; we respectfully submit it under the journal’s provision that longer Research Articles may be submitted. We understand that mandatory page charges of $90 per page apply upon acceptance. The code is public at https://github.com/msks2016/ncRNA-coldstart-benchmark and the benchmark archive is available at https://doi.org/10.5281/zenodo.24195104.',
'The manuscript is not under consideration elsewhere; all authors approve the submission; the authors declare no competing interests. We would be grateful if you would consider this work for Journal of Computational Biology.'
]
# insert after Dear
anchor=d.paragraphs[start]
for text in new_texts:
    new=d.add_paragraph(); anchor._p.addnext(new._p); anchor=new
    r=new.add_run(text); r.font.name='Times New Roman'; r.font.size=Pt(11)
# date / salutation
for q in d.paragraphs:
    if q.text.strip()=='27 December 2026':
        for r in list(q.runs): r._element.getparent().remove(r._element)
        q.add_run('28 December 2026')
    if q.text.strip().startswith('Dear'):
        for r in list(q.runs): r._element.getparent().remove(r._element)
        q.add_run('Dear Editor,')
d.save(p); print('cover updated')
