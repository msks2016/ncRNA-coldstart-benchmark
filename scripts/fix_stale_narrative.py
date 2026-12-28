from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'submission_jcb/JCB_Manuscript.docx'; d=Document(p)
def replace_start(prefix,new_text):
    for para in d.paragraphs:
        if para.text.startswith(prefix):
            for r in list(para.runs): r._element.getparent().remove(r._element)
            r=para.add_run(new_text); r.font.name='Times New Roman'; r.font.size=Pt(10)
            para.alignment=0
            return True
    print('NOT FOUND',prefix[:60]); return False
replace_start('The study does not propose a new predictor','The study does not propose a new predictor; it contributes a reusable evaluation framework and direction-specific evidence. It asks what remains when leakage is removed and cold-start evaluation is enforced. Popularity remains strong; content and graph models exceed popularity when the ncRNA or family is cold, but neither has a robust disease-cold advantage, while label propagation and NCP exploit disease ontology and exceed popularity only when the disease is cold. These findings are relevant beyond ncRNA–disease prediction because they show how popularity and disease identity can dominate AI performance on sparse biomedical graphs.')
replace_start('Our contribution differs from prior model papers','Our contribution differs from prior model papers and from the miRNA benchmark [27] in four ways. First, we evaluate disease-cold generalization rather than random interpolation. Second, we treat disease harmonization as part of the benchmark rather than as preprocessing. Third, we include a popularity baseline and type-matched comparisons, so that a graph model cannot claim credit for degree. Fourth, we report direction-specific results with per-disease uncertainty and release the code and audit artifacts. The benchmark is designed to be reusable, not to identify a winning method.')
replace_start('The content pilot uses one disease-heldout fold','The content baseline uses type-specific logistic models with sequence k-mers, family, host-gene, ontology-similarity and degree features. The initial single-fold disease-cold pilot used no test tuning; the final six-split grid averages repeats 0–2 and folds 1–4 where available (Table 7). Features are standardized on training data, and the model is trained on training positives and sampled training negatives with class balancing. Hyperparameters were fixed before evaluation. The model is intentionally simple: it tests whether the available content representation carries signal beyond degree, not whether a fully optimized content model can be built.')
replace_start('Paired differences are computed over diseases','Paired differences are computed over diseases. Confidence intervals use 1,000 bootstrap resamples of diseases (not pairs, so that diseases with many pairs do not dominate) with seed 20261112 [53]. No multiplicity correction was applied to the descriptive comparisons; the only confirmatory comparison is the pre-specified GraphSAGE-versus-popularity gate. False-discovery-rate control [54] would be appropriate for future multi-model comparisons.')
replace_start('4.5 Content features do not recover a meaningful advantage','4.5 Content features have a direction-specific advantage')
replace_start('We tested type-specific logistic models using sequence k-mers','We tested type-specific logistic models using sequence k-mers, family, host-gene, ontology-similarity and degree features. The initial single-fold disease-cold pilot (Table 3; Fig. 4) was close to or below type-matched popularity: miRNA 0.1049 versus 0.1055, lncRNA 0.1057 versus 0.1029, and circRNA 0.0093 versus 0.0277. The full six-split grid (Table 7) shows that the same content representation exceeds popularity under family, degree, temporal and random cold, is at parity on disease-cold (0.1015 versus 0.1014), and is below popularity on disease closure. Content therefore carries ncRNA-level signal but no robust disease-cold advantage; the pilot is an early signal, not the final benchmark.')
replace_start('Why content did not recover the gap','Why content advantage is direction-specific')
replace_start('Several explanations are possible. Sequence coverage is incomplete','Several explanations are possible. Sequence coverage is incomplete (Section 3.13); circRNA features are host-gene features rather than circRNA sequences, because a reliable, redistributable sequence source was not available; disease representations rely on ontology and name similarity rather than learned embeddings. The final grid shows content at parity on disease-cold but with gains in the ncRNA-cold directions. These results do not show that content is uninformative; they show that the present representation does not outperform degree in the disease-cold direction. Stronger models could use pretrained RNA language models, structure, expression context or pathway-level disease embeddings, and would need the same leakage-free evaluation.')
replace_start('No hyperparameter sweep was run','No hyperparameter sweep was run, because the gate prohibited test tuning and allowed one iteration; a larger sweep might improve the graph model but would increase the risk of overfitting to the test set. This is a fixed-budget disease-cold result. It does not show that all graph models fail and is not a state-of-the-art comparison; it shows that a reasonable graph model trained under the same leakage-free protocol does not automatically outperform degree.')
replace_start('GNNs are a natural choice for association prediction','GNNs are a natural choice for association prediction, and our disease-cold graph result should not discourage their use; it should encourage stronger baselines, inductive evaluation and transparent reporting. A graph model that outperforms popularity under disease-cold evaluation would be a genuine advance, whereas one that outperforms it only under random splits may be measuring degree.')
replace_start('Stronger content models. Pretrained RNA','Stronger content models. Pretrained RNA language models, structure-aware encoders, expression-context features and pathway-level disease embeddings are plausible improvements. The current content model uses k-mers, family, host-gene and ontology features and no learned representations. A future study should test whether a pretrained model outperforms type-matched popularity under the same audits; the benchmark is designed to make this comparison possible without changing the candidate sets or the audit.')
# Table 4 last column CI
for t in d.tables:
    if t.rows and t.rows[0].cells and t.rows[0].cells[0].text.strip()=='Model':
        for row in t.rows:
            if row.cells and row.cells[0].text.strip()=='GraphSAGE/MLP':
                cell=row.cells[4]; cell.text=''; r=cell.paragraphs[0].add_run('−0.0142 to −0.0036'); r.font.name='Times New Roman'; r.font.size=Pt(8)
# Supplementary count and order
for para in d.paragraphs:
    if para.text.strip()=='Supplementary data to this article comprise four machine-readable tables:':
        for r in list(para.runs): r._element.getparent().remove(r._element)
        r=para.add_run('Supplementary data to this article comprise five machine-readable tables:'); r.font.name='Times New Roman'; r.font.size=Pt(10)
        break
# reorder bullets 4 and 5 if present
b4=b5=None
for para in d.paragraphs:
    if para.text.startswith('Online Resource 4:'): b4=para
    if para.text.startswith('Online Resource 5:'): b5=para
if b4 is not None and b5 is not None:
    b4._p.addprevious(b5._p)
d.save(p); print('done')
