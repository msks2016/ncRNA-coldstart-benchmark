from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
R=Path('.'); out=R/'jbcb_pack'
OUT=out/'JBCB_Title_Page.docx'
d=Document(); d.add_heading('Journal of Bioinformatics and Computational Biology — Title Page',level=0)
for line in [
'Article type: Research Paper',
'Running title: COLD-AUDIT: leakage-free cold-start benchmark',
'Title: Cold-start generalization in ncRNA–disease prediction: a leakage-free, chance-aware benchmark',
'Authors: Mohammad Shahinur Karim a,b,*; Zhongliang Ma a; Yanli Li a; Qiyue Song a',
'Affiliations: a Lab of ncRNA and Cancer, School of Life Sciences, Shanghai University, 99 Shangda Road, Baoshan District, Shanghai 200444, China; b 4-Green Research Society, Savar, Dhaka, Bangladesh',
'Corresponding author: Mohammad Shahinur Karim; e-mail: mskarim@shu.edu.cn; telephone: +86 18621870767; fax: not available; ORCID: https://orcid.org/0009-0009-9790-6688',
'Proof/reprint mailing address: Lab of ncRNA and Cancer, School of Life Sciences, Shanghai University, 99 Shangda Road, Baoshan District, Shanghai 200444, China',
'Billing address and contact: Mohammad Shahinur Karim, same address; telephone +86 18621870767; e-mail mskarim@shu.edu.cn',
'Manuscript counts: 6,000 words; 6 figures; 7 tables; 75 references; 23 formatted pages; 178-word abstract.',
'Color printing: none requested. Grayscale figure files are supplied for print; CMYK color files are supplied for the electronic version only.',
'In silico category: The study is computational/in silico. The JBCB instructions state that in silico studies are considered only for open access and that an APC applies; the editorial office is asked to confirm category and charges before processing.',
'Author photographs: to be supplied separately. Biographical sketches are included in the manuscript and in a separate file.',
'ORCID (corresponding): https://orcid.org/0009-0009-9790-6688',
'Declaration: all authors approved the submission; the manuscript is not under consideration elsewhere; no competing interests.'
]:
 p=d.add_paragraph(line)
 for r in p.runs: r.font.name='Times New Roman'; r.font.size=Pt(11)
d.save(OUT)

# Cover letter
d=Document(); d.add_heading('Cover Letter',level=0)
lines=[
'30 December 2026',
'Editor-in-Chief\nJournal of Bioinformatics and Computational Biology',
'Dear Editor,',
'We submit our manuscript, “Cold-start generalization in ncRNA–disease prediction: a leakage-free, chance-aware benchmark”, for consideration as a Research Paper in the Journal of Bioinformatics and Computational Biology.',
'The manuscript presents COLD-AUDIT, a coverage-aware, ontology-tiered, leakage-free evaluation protocol, and applies it to a harmonized benchmark of ncRNA–disease associations. It contributes a reusable protocol and a direction-aware evaluation of popularity, label propagation, network consistency projection, GCN, GraphSAGE/MLP, content and matrix-completion baselines. It deliberately does not claim a new predictor or state-of-the-art performance.',
'The manuscript contains 6,000 words, 6 figures, 7 tables, 75 references and 23 formatted pages. Figures are supplied as grayscale TIFF files for print and CMYK TIFF files for electronic color; no color print is requested. Biographical sketches are supplied; author photographs will follow.',
'The study is computational/in silico. We understand that the JBCB instructions state that articles in the “In silico studies” category are considered only for open access publication and that an Article Processing Charge applies. We have not selected a fee-bearing option, and we would be grateful for the editorial office’s confirmation of the applicable category and charges before the manuscript is processed.',
'All authors have approved the submission. The manuscript is not under consideration elsewhere, and the authors declare no competing interests. Mohammad Shahinur Karim’s ORCID is https://orcid.org/0009-0009-9790-6688.',
'Sincerely,',
'Mohammad Shahinur Karim (corresponding author)\nLab of ncRNA and Cancer, School of Life Sciences, Shanghai University, 99 Shangda Road, Baoshan District, Shanghai 200444, China\nE-mail: mskarim@shu.edu.cn; telephone: +86 18621870767']
for t in lines:
 p=d.add_paragraph(t)
 for r in p.runs: r.font.name='Times New Roman'; r.font.size=Pt(11)
d.save(out/'JBCB_Cover_Letter.docx')

# Copyright transfer
d=Document(); d.add_heading('Copyright Transfer Form',level=0)
for t in [
'Journal of Bioinformatics and Computational Biology',
'Article title: Cold-start generalization in ncRNA–disease prediction: a leakage-free, chance-aware benchmark',
'Authors: Mohammad Shahinur Karim, Zhongliang Ma, Yanli Li and Qiyue Song',
'We confirm that this manuscript is our original work, has not been published previously, and is not under consideration for publication elsewhere. Upon acceptance, the authors transfer copyright of the article to World Scientific Publishing Europe Ltd. The authors retain the right to self-archive the accepted version in accordance with the publisher’s policy.',
'The article contains no material that is unlawful, defamatory, fabricated, plagiarized or otherwise in violation of the publisher’s terms. All third-party material, if any, has been identified and permission obtained.',
'Corresponding author signature: ____________________________________',
'Name: Mohammad Shahinur Karim            Date: __________________',
'Return to: JBCB in-house Editor, fax +65-6-467-7667, or upload the signed form with the submission.'
]:
 p=d.add_paragraph(t)
 for r in p.runs: r.font.name='Times New Roman'; r.font.size=Pt(11)
d.save(out/'JBCB_Copyright_Transfer_Form.docx')

# Bios
d=Document(); d.add_heading('Biographical Sketches',level=0)
bios=[('Mohammad Shahinur Karim','is a researcher at the Lab of ncRNA and Cancer, School of Life Sciences, Shanghai University, and at 4-Green Research Society. His research focuses on machine learning for ncRNA–disease association prediction, evaluation methodology and reproducibility.'),('Zhongliang Ma','works at the Lab of ncRNA and Cancer, School of Life Sciences, Shanghai University. His research interests include ncRNA biology, cancer and translational bioinformatics.'),('Yanli Li','works at the Lab of ncRNA and Cancer, School of Life Sciences, Shanghai University. Her research interests include non-coding RNA function and disease mechanisms.'),('Qiyue Song','works at the Lab of ncRNA and Cancer, School of Life Sciences, Shanghai University. Her research interests include bioinformatics and computational biology.')]
for name,bio in bios:
 p=d.add_paragraph(); r=p.add_run(name+' '); r.bold=True; p.add_run(bio)
 for r in p.runs: r.font.name='Times New Roman'; r.font.size=Pt(11)
d.add_paragraph('Photographs of the authors will be supplied separately.')
d.save(out/'JBCB_Author_Biographies.docx')
print('docs')
