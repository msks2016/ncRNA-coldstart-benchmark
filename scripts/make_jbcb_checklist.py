from docx import Document
from docx.shared import Pt
from pathlib import Path
dest=Path('jbcb_pack/JBCB_Submission_Checklist.docx')
d=Document(); d.add_heading('JBCB submission checklist',level=0)
items=[
('Manuscript','JBCB_Manuscript.docx — World Scientific JBCB template; 10 pt Times; 23 formatted pages; 6 embedded figures; 7 embedded tables; 75 numbered references; numeric citations.'),
('Title page','JBCB_Title_Page.docx — article type, authors, affiliations, corresponding author, ORCID, full mailing address, billing contact and counts.'),
('Cover letter','JBCB_Cover_Letter.docx — Research Paper; states the in silico/open-access issue for editorial confirmation.'),
('Copyright','JBCB_Copyright_Transfer_Form.docx — sign and return/upload; fax +65-6-467-7667.'),
('Biographies','JBCB_Author_Biographies.docx — biographical sketches; photographs to be supplied separately.'),
('Figures','JBCB figures: Karim_fig1.tif–Karim_fig6.tif (grayscale, 600 dpi) for print; Karim_fig1_color.tif–Karim_fig6_color.tif (CMYK, 300 dpi) for electronic color. Embedded in the manuscript as grayscale.'),
('Tables','Seven tables are embedded in the manuscript; source XLSX files are also supplied.'),
('Supplementary','JBCB_Supplementary_Information.docx; JBCB_Supplementary_Details.docx; Online_Resource_5.xlsx.'),
('ORCID','Corresponding author ORCID supplied: 0009-0009-9790-6688.'),
('AI declaration','Present in the manuscript.'),
('Color charge','No color print requested. Do not select color print unless a $200 per color figure agreement is accepted.'),
('Length charge','23 formatted pages versus 15 free pages for a Research Paper: 8 excess pages at US$40/page if processed as a Research Paper. Confirm before submission.'),
('In silico charge','JBCB instructions state that in silico studies are considered only for open access and that an APC applies. This study is computational/in silico. Do not submit unless you accept or receive written confirmation of the applicable APC/category.'),
]
for k,v in items:
 p=d.add_paragraph(); r=p.add_run(k+': '); r.bold=True; p.add_run(v)
 for r in p.runs: r.font.name='Times New Roman'; r.font.size=Pt(10)
d.add_paragraph('Submission portal: https://www.editorialmanager.com/jbcb/ (confirm current EM link on the journal website).')
d.save(dest)
print('checklist')
