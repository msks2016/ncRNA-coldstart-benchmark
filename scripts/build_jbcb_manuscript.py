from pathlib import Path
from copy import deepcopy
import json,re
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table
from docx.oxml import OxmlElement

ROOT=Path('.')
template=ROOT/'/tmp/jbcb_doc/ws-jbcb.docx'
if not template.exists(): template=Path('/tmp/jbcb_doc/ws-jbcb.docx')
new=Document(template)
def no_number(p):
    pPr=p._p.get_or_add_pPr()
    numPr=pPr.find(qn('w:numPr'))
    if numPr is None:
        numPr=OxmlElement('w:numPr'); pPr.append(numPr)
    for ch in list(numPr): numPr.remove(ch)
    numId=OxmlElement('w:numId'); numId.set(qn('w:val'),'0'); numPr.append(numId)
# clear body except sectPr
body=new.element.body
sect=body.find(qn('w:sectPr'))
for child in list(body):
    if child is not sect: body.remove(child)

# headers/running title
new.sections[0].different_first_page_header_footer=True
# first page header already journal; default header running title
for p in new.sections[0].header.paragraphs:
    if 'Instructions for Typing' in p.text:
        p.text='\u00A0\u00A0COLD-AUDIT: leakage-free cold-start benchmark'
for p in new.sections[0].even_page_header.paragraphs:
    if "Author’s Names" in p.text or 'Author' in p.text:
        p.text='Karim et al.'

TITLE='Cold-start generalization in ncRNA–disease prediction: a leakage-free, chance-aware benchmark'
# Title
t=new.add_paragraph(style='Journal Title'); tr=t.add_run(TITLE); tr.font.all_caps=False
# Authors
def add_author(name,sup):
    p=new.add_paragraph(style='Author'); r=p.add_run(name); r2=p.add_run(sup); r2.font.superscript=True
add_author('Mohammad Shahinur Karim','a,b,*')
add_author('Zhongliang Ma','a')
add_author('Yanli Li','a')
add_author('Qiyue Song','a')
# Affiliations
for txt in [
'a Lab of ncRNA and Cancer, School of Life Sciences, Shanghai University, 99 Shangda Road, Baoshan District, Shanghai 200444, China',
'b 4-Green Research Society, Savar, Dhaka, Bangladesh']:
    p=new.add_paragraph(txt,style='Affiliation')
# corresponding footnote-like paragraph
p=new.add_paragraph(style='Text')
r=p.add_run('*Corresponding author. Mailing address for proofs: Lab of ncRNA and Cancer, School of Life Sciences, Shanghai University, 99 Shangda Road, Baoshan District, Shanghai 200444, China. E-mail: mskarim@shu.edu.cn; telephone: +86 18621870767; ORCID: https://orcid.org/0009-0009-9790-6688.')
r.font.size=Pt(8)
# Abstract
abstract='Trustworthy artificial intelligence for biomedical discovery requires evaluation that separates true generalization from memorization, leakage and popularity bias. We present COLD-AUDIT, a coverage-aware, ontology-tiered, leakage-free protocol for disease-cold evaluation, and apply it to ncRNA–disease association prediction. The benchmark uses HMDD v4.0, LncRNADisease v3.0, CircR2Disease v2.0, MeSH and DOID, contains 44,273 unique pairs and 2,723 reviewed disease strings, and includes 11 audited split families that passed leakage, ontology-closure, temporal, family and tier-bypass checks. We compared type-matched popularity, label propagation, network consistency projection, GCN, GraphSAGE/MLP, content and matrix completion. Popularity reached macro MRR 0.0938 on a warm test and 0.0870 under disease-cold evaluation. Analytic chance was 0.0053–0.0055 per split; family and degree splits were below chance for every model (0.0009–0.0027) and are uninformative. In temporal cold, content and GraphSAGE exceeded popularity; under disease-cold evaluation GraphSAGE was below matched popularity (0.0945 vs 0.1032; difference −0.0087, 95% CI −0.0142 to −0.0036). Label propagation and NCP exceeded popularity in disease-cold, but matrix completion scored none of 5,580 pairs; GCN did not exceed popularity. COLD-AUDIT makes cold-start claims testable in both directions and reusable.'
new.add_paragraph(abstract,style='Abstract')
new.add_paragraph('Keywords: ncRNA–disease association; cold-start prediction; benchmark; data leakage; popularity baseline; graph neural network',style='Abstract')

# body converted
conv=json.load(open('jbcb_body.json'))
current=Document('submission_cbio/CurrentBioinformatics_Manuscript.docx')
# locate elements
children=list(current.element.body)
start_i=next(i for i,x in enumerate(children) if x.tag==qn('w:p') and ''.join(t.text or '' for t in x.iter(qn('w:t'))).strip()=='1. Introduction')
end_i=next(i for i,x in enumerate(children) if x.tag==qn('w:p') and ''.join(t.text or '' for t in x.iter(qn('w:t'))).strip()=='References')
ci=0
for child in children[start_i:end_i]:
    if child.tag==qn('w:p'):
        # get text/style
        txt=''.join(t.text or '' for t in child.iter(qn('w:t')))
        if ci>=len(conv): break
        item=conv[ci]; ci+=1
        text=re.sub(r'\s+([.,;:])', r'\1', item['text'])
        style=item['style']
        # map captions
        if text.startswith('Fig. '): style='Figure Caption'
        elif text.startswith('Table '): style='Table Caption'
        elif style=='Heading 1': style='Heading 1'
        elif style=='Heading 2': style='Heading 2'
        elif style in ('Normal','Text Indent'): style='Text'
        elif style in ('List Bullet','List','List Paragraph','NList','AList'): style='List'
        elif style not in ('Heading 1','Heading 2','Figure Caption','Table Caption'): style='Text'
        # heading capitalization
        if style=='Heading 1' and text.strip()=='2. Materials and methods': text='2. Materials and Methods'
        # add image before figure caption
        if text.startswith('Fig. '):
            m=re.match(r'Fig\.\s*(\d+)',text)
            if m:
                img=Path(f'jbcb_pack/Figures/Karim_fig{m.group(1)}.png')
                if img.exists():
                    pic=new.add_paragraph(style='Picture')
                    pic.alignment=WD_ALIGN_PARAGRAPH.CENTER
                    pic.paragraph_format.keep_together=True
                    pic.paragraph_format.keep_with_next=True
                    pic.paragraph_format.line_spacing=1.0
                    pic.add_run().add_picture(str(img),width=Inches(5.0))
        p=new.add_paragraph(style=style)
        if style in ('Heading 1','Heading 2','Reference'): no_number(p)
        # split citation markers
        pos=0
        for m in re.finditer(r'\{\{CITE:([0-9,]+)\}\}',text):
            if m.start()>pos:
                p.add_run(text[pos:m.start()])
            rr=p.add_run(m.group(1)); rr.font.superscript=True
            pos=m.end()
        if pos<len(text): p.add_run(text[pos:])
    elif child.tag==qn('w:tbl'):
        new.element.body.insert(len(new.element.body)-1, deepcopy(child))

# references
rh=new.add_paragraph('References',style='Heading 1'); no_number(rh)
J=json.load(open('jbcb_refs.json'))
for n,l in enumerate(J['order'],1):
    rp=new.add_paragraph(f'{n}. {J["refs"][l]}',style='Reference'); no_number(rp)
# biography heading
bh=new.add_paragraph('Biographical Sketches',style='Heading 1'); no_number(bh)
bios=[
('Mohammad Shahinur Karim','is a researcher at the Lab of ncRNA and Cancer, School of Life Sciences, Shanghai University, and at 4-Green Research Society. His research focuses on machine learning for ncRNA–disease association prediction, evaluation methodology and reproducibility.'),
('Zhongliang Ma','works at the Lab of ncRNA and Cancer, School of Life Sciences, Shanghai University. His research interests include ncRNA biology, cancer and translational bioinformatics.'),
('Yanli Li','works at the Lab of ncRNA and Cancer, School of Life Sciences, Shanghai University. Her research interests include non-coding RNA function and disease mechanisms.'),
('Qiyue Song','works at the Lab of ncRNA and Cancer, School of Life Sciences, Shanghai University. Her research interests include bioinformatics and computational biology.'),
]
for name,bio in bios:
    p=new.add_paragraph(style='Text'); r=p.add_run(name+' '); r.bold=True; p.add_run(bio)
# save
new.save('jbcb_pack/JBCB_Manuscript.docx')
print('saved')
