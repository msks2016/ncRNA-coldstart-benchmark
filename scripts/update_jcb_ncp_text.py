from pathlib import Path
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
ROOT=Path(__file__).resolve().parents[1]; p=ROOT/'submission_jcb/JCB_Manuscript.docx'; d=Document(p)
# add reference 62 after 61
for para in d.paragraphs:
 if para.text.strip().startswith('61. Zhou D'):
  new=para.insert_paragraph_before('62. Gu C, Liao B, Li X, Li K (2016) Network consistency projection for human miRNA–disease associations inference. Sci Rep 6:36054. https://doi.org/10.1038/srep36054.')
  for r in new.runs: r.font.name='Times New Roman'; r.font.size=Pt(9)
  break
# extend 3.6 baselines paragraph
for para in d.paragraphs:
 if para.text.startswith('To test whether the negative graph result is specific'):
  for r in list(para.runs): r._element.getparent().remove(r._element)
  r=para.add_run('To test whether the negative graph result is specific to the hand-written stress test, we added three published baselines under the same splits, candidate sets and evaluation rules. The first is a one-step label-propagation baseline (LP) [61]. For a test disease d and candidate ncRNA n, it scores the similarity-weighted training associations of n: s(d,n) = sum_{d′∈D_train} S(d,d′)A(d′,n) / sum_{d′∈D_train} S(d,d′), where A is the training association matrix and S is a disease similarity matrix built only from MeSH ancestry and disease-name tokens (name weight 0.3). Because d can have no training associations, LP can score a disease-cold pair through similarity to known diseases. The second is the network consistency projection baseline (NCP) [62], P = S_n A + A S_d, where S_n is a top-k sequence/family ncRNA similarity and S_d is the same disease similarity; NCP is a published domain-specific method for ncRNA–disease association inference adapted to all three ncRNA types. The third is a two-layer bipartite GCN [24] with the same node features, training edges and early-stopping protocol as the GraphSAGE/MLP stress test. All three baselines use only training labels; validation selects early stopping; test pairs never enter the graph or candidate construction. None is claimed to be state-of-the-art.')
  r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
  break
# 5.10 update
for para in d.paragraphs:
 if para.text.startswith('This study does not reimplement a specific published ncRNA'):
  for r in list(para.runs): r._element.getparent().remove(r._element)
  r=para.add_run('This study does not reimplement every published ncRNA–disease predictor. Published methods differ in disease vocabulary, candidate-set construction, negative sampling and feature requirements, and many depend on resources that could not be redistributed here. We include three published baselines—label propagation, network consistency projection and a two-layer GCN—under the same splits, candidate sets and evaluation rules; they are not claimed to be state-of-the-art predictors. A like-for-like reimplementation of further domain-specific methods remains separate work, and tuning one method while holding another at default settings would create an asymmetric comparison. The fixed-budget GraphSAGE/MLP and GCN are stress tests of whether reasonable graph models exceed a strong popularity prior; label propagation and NCP are published similarity baselines. The benchmark is model-agnostic: future work can add more domain-specific methods to the same harness without changing the splits, candidate sets or audits.')
  r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
  break
# limitations domain line
for para in d.paragraphs:
 if para.text.startswith('Baseline scope. The six-split LP/popularity/matrix comparison uses repeat 0 and fold 0'):
  for r in list(para.runs): r._element.getparent().remove(r._element)
  r=para.add_run('Baseline scope. The six-split LP/NCP/popularity/matrix comparison uses repeat 0 and fold 0; all six GCN rows are three-seed means, GraphSAGE results are reported for all six splits in Table 6, and content results are reported in Table 7. The GCN DOID rows and the two additional temporal splits are single-seed. NCP is the domain-specific published baseline; it is adapted to all three ncRNA types and is not claimed to be state-of-the-art. LP and NCP use disease ontology and name similarity, so their disease-cold advantage is an ontology-proximity result, not a general predictive claim.')
  r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
  break
d.save(p)
print('saved')
