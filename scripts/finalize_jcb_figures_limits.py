from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'submission_jcb/JCB_Manuscript.docx'; d=Document(p)
# replace Figure 1 image and caption
for para in list(d.paragraphs):
    if para.text.strip().startswith('Fig. 1'):
        prev=para._p.getprevious()
        if prev is not None and prev.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}drawing'):
            prev.getparent().remove(prev)
        new=para.insert_paragraph_before(); new.alignment=WD_ALIGN_PARAGRAPH.CENTER
        new.add_run().add_picture(str(ROOT/'submission_jcb/Fig1_user.png'), width=Inches(6.2))
        for r in list(para.runs): r._element.getparent().remove(r._element)
        r=para.add_run('Fig. 1'); r.bold=True
        r2=para.add_run(' COLD-AUDIT benchmark construction and evaluation pipeline. Raw sources (69,362 records) are deduplicated to 44,273 pairs, harmonized to 2,723 disease strings, tiered with MeSH primary and DOID sensitivity, split into 11 families (up to 10 repeats), and audited with a tier-bypass check. All splits are constructed after disease harmonization; no test or validation group enters training')
        r.font.name='Times New Roman'; r.font.size=Pt(9); r2.font.name='Times New Roman'; r2.font.size=Pt(9)
        break
# limitations: remove all body paragraphs between headings 6 and 7, insert three
texts=[
 'Ontology and corpus scope. Distinct-string DOID coverage is 64.5% and record coverage is 89.4%; MeSH is the primary disease layer and DOID is a sensitivity layer, not a complete ontology mapping. The corpus is dominated by cancer and well-studied ncRNAs, so absolute baseline levels may differ in other resources.',
 'Human review. Reviewer A completed all 2,723 strings; reviewer B completed a targeted 443-string sample. This is not full double curation; exact-DOID agreement is reported only where both reviewers mapped a DOID.',
 'Scope of evidence. All claims are computational. COLD-AUDIT is model-agnostic and was evaluated on six curated ncRNA–disease resources; extension to other ncRNA types, disease areas or temporal settings requires re-running the same audits.']
# locate headings
lim_i=next(i for i,q in enumerate(d.paragraphs) if q.style.name.startswith('Heading') and q.text.strip()=='6. Limitations')
con_i=next(i for i,q in enumerate(d.paragraphs) if q.style.name.startswith('Heading') and q.text.strip()=='7. Conclusions')
for q in list(d.paragraphs[lim_i+1:con_i]):
    q._element.getparent().remove(q._element)
anchor=d.paragraphs[lim_i+1] if lim_i+1 < len(d.paragraphs) else None
# insert before Conclusions
for text in texts:
    new=d.add_paragraph(text)
    # move before conclusions heading (now find by text)
    con=next(q for q in d.paragraphs if q.style.name.startswith('Heading') and q.text.strip()=='7. Conclusions')
    con._p.addprevious(new._p)
    for r in new.runs: r.font.name='Times New Roman'; r.font.size=Pt(10)
# data availability in main and title page
new_da='The benchmark archive is available at the Zenodo concept DOI https://doi.org/10.5281/zenodo.24195104. Code and derived tables are included in the archive; the public code repository will be linked on acceptance. Raw HMDD, LncRNADisease, CircR2Disease, miRBase and GENCODE data are not redistributed; only identifiers, derived tables and hashes are released where licences permit.'
for para in d.paragraphs:
    if para.text.startswith('The benchmark archive'):
        for r in list(para.runs): r._element.getparent().remove(r._element)
        r=para.add_run(new_da); r.font.name='Times New Roman'; r.font.size=Pt(10); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
        break
d.save(p)
# title page data availability
p=ROOT/'submission_jcb/JCB_Title_Page.docx'; d=Document(p)
for para in d.paragraphs:
    if para.text.startswith('The benchmark archive'):
        for r in list(para.runs): r._element.getparent().remove(r._element)
        r=para.add_run(new_da); r.font.name='Times New Roman'; r.font.size=Pt(9); para.alignment=WD_ALIGN_PARAGRAPH.LEFT
        break
d.save(p)
print('saved')
