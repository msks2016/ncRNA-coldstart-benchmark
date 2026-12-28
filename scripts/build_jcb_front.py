from pathlib import Path
from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'submission_jcb'; TNR='Times New Roman'
def base(d,size=11):
 st=d.styles['Normal']; st.font.name=TNR; st.font.size=Pt(size); st.paragraph_format.space_after=Pt(6); st.paragraph_format.line_spacing=1.15
 s=d.sections[0]; s.page_width=Cm(21); s.page_height=Cm(29.7); s.left_margin=s.right_margin=s.top_margin=s.bottom_margin=Cm(2.5)
def run(p,text,size=11,bold=False):
 r=p.add_run(text); r.font.name=TNR; r.font.size=Pt(size); r.bold=bold; r.font.color.rgb=RGBColor(0,0,0)
d=Document(); base(d)
p=d.add_paragraph(); run(p,'Cover letter',14,True)
d.add_paragraph('27 December 2026')
d.add_paragraph('Editorial Office\nJournal of Computational Biology')
d.add_paragraph('Dear Professor Singh,')
d.add_paragraph('We submit our manuscript, “Cold-start generalization in ncRNA–disease association prediction: a leakage-free evaluation protocol, a popularity baseline and a fixed-budget graph stress test”, for consideration as a benchmark/reproducibility study.')
d.add_paragraph('We formalized COLD-AUDIT, a coverage-aware, ontology-tiered, leakage-free evaluation protocol, and applied it to a harmonized disease-cold benchmark built from HMDD v4.0, LncRNADisease v3.0, CircR2Disease v2.0, MeSH and DOID. The benchmark contains 44,273 unique ncRNA–disease pairs, 2,723 manually reviewed disease strings and 11 audited split families. We added two published generic baselines, label propagation and a GCN, and compared both with type-matched popularity across six split families.')
d.add_paragraph('The results are deliberately cautious. A degree-only popularity baseline is strong; type-specific content features do not recover a meaningful advantage; warm-start matrix completion has no cold-disease path; and the fixed-budget GraphSAGE/MLP does not exceed popularity. A published label-propagation baseline exceeds popularity on the primary disease-cold split (0.1196 vs 0.1014) but fails under temporal, family and degree cold, and a published GCN does not exceed popularity. We do not claim a new predictor or state-of-the-art performance. We claim a reusable evaluation protocol that makes cold-start claims testable and direction-aware.')
d.add_paragraph('The journal’s scope states that articles benchmarking existing approaches are welcome under Reviews. We would be grateful if the editor would consider the manuscript under the Reviews/benchmark category; if a Research Article is more appropriate, we would be happy to have it assessed under that category. The manuscript is not under consideration elsewhere; all authors approve the submission; the authors declare no competing interests.')
d.add_paragraph('Sincerely,')
d.add_paragraph('Mohammad Shahinur Karim\nLab of ncRNA and Cancer, School of Life Sciences, Shanghai University, Shanghai 200444, China\nE-mail: mskarim@shu.edu.cn\nORCID: 0009-0009-9790-6688')
d.save(OUT/'JCB_Cover_Letter.docx')
print('cover saved')
