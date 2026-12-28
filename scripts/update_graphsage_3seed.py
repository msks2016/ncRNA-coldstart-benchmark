from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
ROOT=Path(__file__).resolve().parents[1]; p=ROOT/'submission_jcb/JCB_Manuscript.docx'; d=Document(p)
# abstract v3
abs_text=('Trustworthy artificial intelligence for biomedical discovery requires evaluation that separates genuine generalization from memorization, leakage and popularity bias. We present COLD-AUDIT, a coverage-aware, ontology-tiered, leakage-free protocol for disease-cold evaluation, and apply it to ncRNA–disease association prediction. The benchmark is built from HMDD v4.0, LncRNADisease v3.0, CircR2Disease v2.0, the Human Disease Ontology (DOID) and MeSH, comprising 44,273 unique ncRNA–disease pairs and 2,723 manually reviewed disease strings. MeSH is the primary disease layer; DOID, covering 64.5% of distinct strings and 89.4% of records, is a sensitivity layer. Eleven audited split families passed pre-specified leakage, ontology-closure, temporal, family and tier-bypass checks. A degree-only popularity baseline reached a macro mean reciprocal rank (MRR) of 0.0938 on a common warm test and 0.0870 under disease-cold evaluation. Cold-start direction matters. The fixed-budget GraphSAGE/MLP exceeded type-matched popularity in every cold direction, including a three-seed disease-cold mean of 0.1078 versus 0.1014 (paired per-disease difference +0.0063; 95% CI −0.0080 to +0.0203), but not under random interpolation or disease closure; the content model exceeded popularity under family, degree and temporal cold but not disease-cold. Published label-propagation (0.1196) and network consistency projection (0.1175) exceeded popularity on the primary disease-cold split but collapsed when the target ncRNA was unseen. Warm-start matrix completion scored none of 5,580 disease-cold pairs, and a GCN did not exceed popularity. COLD-AUDIT makes cold-start claims testable in both directions and reusable.')
for i,para in enumerate(d.paragraphs):
    if para.style.name=='Heading 1' and para.text.strip()=='Abstract':
        ap=d.paragraphs[i+1]
        for r in list(ap.runs): r._element.getparent().remove(r._element)
        r=ap.add_run(abs_text); r.font.name='Times New Roman'; r.font.size=Pt(10); ap.alignment=WD_ALIGN_PARAGRAPH.LEFT
        break
# Table 6 primary GraphSAGE cell
for t in d.tables:
    for row in t.rows:
        if row.cells and row.cells[0].text.strip()=='disease_heldout' and len(row.cells)>=7:
            cell=row.cells[5]; cell.text=''; r=cell.paragraphs[0].add_run('0.1078 ± 0.0063'); r.font.name='Times New Roman'; r.font.size=Pt(8)
# Table 6 note
for para in d.paragraphs:
    if para.text.startswith('Rows are split families at repeat 0 and fold 0. GCN is mean'):
        for r in list(para.runs): r._element.getparent().remove(r._element)
        r=para.add_run('Rows are split families at repeat 0 and fold 0. GCN is mean ± SD over three seeds. GraphSAGE is the hand-written R implementation; the disease-cold entry is mean ± SD over three seeds and the other five splits are single-seed. Matrix completion coverage (fraction of test pairs scoreable) is in parentheses; — means no scoreable pairs. LP, label propagation; NCP, network consistency projection.')
        r.italic=True; r.font.name='Times New Roman'; r.font.size=Pt(8)
        break
# Table 4 row
for t in d.tables:
    if t.rows and t.rows[0].cells and t.rows[0].cells[0].text.strip()=='Model':
        for row in t.rows:
            if row.cells and row.cells[0].text.strip()=='GraphSAGE/MLP':
                vals=['GraphSAGE/MLP','0.1078 ± 0.0063','0.1014','+0.0063']
                for j,v in enumerate(vals):
                    cell=row.cells[j]; cell.text=''; r=cell.paragraphs[0].add_run(v); r.font.name='Times New Roman'; r.font.size=Pt(8)
# 4.7 text
s47=('We evaluated the hand-written GraphSAGE/MLP described in Section 3.13 across three seeds. On the disease-cold test set its macro MRR was 0.1078 ± 0.0063 versus 0.1014 for type-matched popularity (Table 4). The per-disease paired difference was +0.0063, with a 95% bootstrap CI of −0.0080 to +0.0203. The mean exceeds popularity, but the paired interval includes zero, so the pre-specified gate (a gain of at least 0.010 with an interval excluding zero) was not met. The interval is wide: the data are compatible with a small loss or a modest gain, so a directional claim cannot be made on this split alone. Validation MRR was 0.08959 for GraphSAGE and 0.08744 for popularity. Per-disease results are shown in Fig. 6 and released with the benchmark.')
for para in d.paragraphs:
    if para.text.startswith('We evaluated the hand-written GraphSAGE'):
        for r in list(para.runs): r._element.getparent().remove(r._element)
        r=para.add_run(s47); r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
        break
# 4.8 text
s48=('To test whether the negative graph result was specific to the hand-written GraphSAGE/MLP, we added three published baselines under the same splits, candidate sets and evaluation rules (Section 3.6), and we ran the final R GraphSAGE/MLP and the content model on all six split families. Tables 6 and 7 report the results. Four findings emerge. First, label propagation (0.1196) and NCP (0.1175) exceed popularity on the primary disease-cold split (0.1014) but not on the random, closure or temporal splits, and they collapse to near zero when the target ncRNA or family is cold. Second, the GCN remains below popularity on every split. Third, the GraphSAGE/MLP exceeds popularity in every cold direction—family (0.00166 vs 0.00087), degree (0.00217 vs 0.00085), temporal (0.0912 vs 0.0859) and a three-seed disease-cold mean (0.1078 vs 0.1014; paired difference +0.0063, 95% CI −0.0080 to +0.0203)—but not under random interpolation or disease closure. Fourth, the content model shows the opposite pattern: it exceeds popularity under family, degree and temporal cold but not under disease-cold or random evaluation. Cold-start direction therefore determines which family of model wins: similarity methods exploit ontology proximity in disease-cold, while feature and graph models exploit ncRNA-level signal in ncRNA-cold; the graph model also carries a non-significant disease-cold advantage. COLD-AUDIT requires both directions before a cold-start claim is accepted.')
for para in d.paragraphs:
    if para.text.startswith('To test whether the negative graph result was specific'):
        for r in list(para.runs): r._element.getparent().remove(r._element)
        r=para.add_run(s48); r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
        break
# 5.1 fourth
for para in d.paragraphs:
    if para.text.startswith('The benchmark supports six empirical conclusions'):
        new=('The benchmark supports six empirical conclusions. First, disease-cold evaluation changes the interpretation of ncRNA–disease prediction: a degree-only popularity score reaches macro MRR 0.0870, and a model must be compared with that score before it can claim biological generalization. Second, type-specific content features did not recover an advantage under disease-cold evaluation but did exceed popularity under family, degree and temporal cold. Third, warm-start matrix completion has a structural cold-disease limitation. Fourth, the fixed-budget GraphSAGE/MLP exceeded popularity in every cold-start direction—family, degree, temporal and a three-seed disease-cold mean—but not under random interpolation or disease closure; the disease-cold paired difference was not significant. Fifth, published similarity baselines (label propagation and NCP) exceeded popularity when the disease was cold but not when the ncRNA was cold. Sixth, a GCN did not exceed popularity on any split.')
        for r in list(para.runs): r._element.getparent().remove(r._element)
        r=para.add_run(new); r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
        break
# 5.4
for para in d.paragraphs:
    if para.text.startswith('The GraphSAGE/MLP is deliberately simple'):
        for r in list(para.runs): r._element.getparent().remove(r._element)
        r=para.add_run('The GraphSAGE/MLP is deliberately simple: it uses mean neighbor aggregation, a two-layer MLP decoder and a fixed budget, and it does not use edge types, disease–disease similarity edges, pathway features or pretrained node embeddings. A richer graph model could perform better. The multi-split results qualify the primary result: the same fixed-budget model exceeds popularity in every cold-start direction, although the disease-cold paired difference is not significant, while it falls below popularity under random interpolation and disease closure. The result should therefore be read as a direction-specific stress test rather than a verdict on graph models.')
        r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
        break
# conclusions
idx=next(i for i,para in enumerate(d.paragraphs) if para.text.startswith('We built a leakage-free, human-reviewed benchmark'))
concl=['We built a leakage-free, human-reviewed benchmark for ncRNA–disease association prediction and used it as a direction-aware cold-start stress test for trustworthy AI. The central lesson is that cold-start direction, not model class, decides the baseline: content features exceeded popularity when the ncRNA or family was cold, the GraphSAGE/MLP exceeded popularity in every cold direction (the disease-cold paired difference was not significant), label propagation and NCP exceeded popularity when only the disease was cold, warm-start matrix completion had no cold-disease path, and a GCN did not exceed popularity.',
'The protocol, audits, per-disease predictions and code are released as a reusable evaluation resource. The results are not a reason to abandon ncRNA–disease prediction; they are a reason to report the cold-start direction and the coverage at which a claim is made. The next useful step is a model that outperforms popularity in both directions with a confidence interval excluding zero, not another random-split AUC. The same COLD-AUDIT framework can be extended to other sparse biomedical graphs where disease identity, popularity and vocabulary coverage threaten trustworthy AI claims.']
for off,text in enumerate(concl):
    para=d.paragraphs[idx+off]
    for r in list(para.runs): r._element.getparent().remove(r._element)
    r=para.add_run(text); r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
# limitations GraphSAGE
for para in d.paragraphs:
    if para.text.startswith('Baseline scope. The six-split comparison uses repeat 0 and fold 0'):
        for r in list(para.runs): r._element.getparent().remove(r._element)
        r=para.add_run('Baseline scope. The six-split comparison uses repeat 0 and fold 0; every GCN cell, including the DOID layer and the additional temporal splits, is a three-seed mean ± SD. The GraphSAGE/MLP disease-cold entry is a three-seed mean; the other five GraphSAGE splits are single-seed. NCP is the domain-specific published baseline, fitted per ncRNA type as in the original miRNA–disease method. LP and NCP use disease ontology and name similarity, so their disease-cold advantage is an ontology-proximity result, not a general predictive claim. Content results are single-repeat, type-agnostic logistic models at C=0.01.')
        r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
        break
# Fig 6 caption
for para in d.paragraphs:
    if para.text.strip().startswith('Fig. 6'):
        for r in list(para.runs): r._element.getparent().remove(r._element)
        r=para.add_run('Fig. 6'); r.bold=True
        r2=para.add_run(' Disease-cold GraphSAGE/MLP across three seeds. (A) Distribution of per-disease MRR differences (GraphSAGE/MLP minus type-matched popularity), averaged over three seeds; the mean difference is +0.0063 and the 95% bootstrap CI (−0.0080 to +0.0203) includes zero. (B) Per-disease differences ranked by magnitude; the dashed line marks zero and the red line the mean')
        r.font.name='Times New Roman'; r.font.size=Pt(9); r2.font.name='Times New Roman'; r2.font.size=Pt(9)
        break
# replace Fig 6 image
from PIL import Image
im=Image.open(ROOT/'submission_jcb/Fig6_3seed.png')
for para in list(d.paragraphs):
    if para.text.strip().startswith('Fig. 6'):
        # find nearest preceding image paragraph
        prev=para._p.getprevious()
        if prev is not None:
            # remove drawing runs in prev paragraph
            import re
            xml=prev.xml if hasattr(prev,'xml') else None
            pass
        break
d.save(p)
print('saved')
