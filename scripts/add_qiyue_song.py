from pathlib import Path
from docx import Document
from docx.shared import Pt
import re
ROOT=Path(__file__).resolve().parents[1]
# Manuscript
p=ROOT/'submission_jcb/JCB_Manuscript.docx'; d=Document(p)
for para in d.paragraphs:
    if para.text.startswith('Mohammad Shahinur Karim a,b,*'):
        # append to last run / paragraph preserving bold
        para.runs[-1].text=para.runs[-1].text.replace('Yanli Li a','Yanli Li a, Qiyue Song a')
        break
for para in d.paragraphs:
    if para.text.startswith('Mohammad Shahinur Karim: Conceptualization'):
        # append a new run at paragraph end
        r=para.add_run(' Qiyue Song: Validation, Writing – review & editing.')
        r.font.name='Times New Roman'; r.font.size=Pt(10)
        break
d.save(p)
# Title page
p=ROOT/'submission_jcb/JCB_Title_Page.docx'; d=Document(p)
for para in d.paragraphs:
    if para.text.startswith('Mohammad Shahinur Karim') and 'Zhongliang Ma' in para.text:
        # append ', Qiyue Song' + superscript a
        para.add_run(', Qiyue Song')
        r=para.add_run('a'); r.font.superscript=True
        break
for para in d.paragraphs:
    if para.text.startswith('Other e-mail addresses'):
        para.runs[-1].text=para.runs[-1].text.rstrip()+' ; song_qiyue@hotmail.com (Q. Song).'
        break
for para in d.paragraphs:
    if para.text.startswith('Mohammad Shahinur Karim: Conceptualization'):
        r=para.add_run(' Qiyue Song: Validation, Writing – review & editing.')
        r.font.name='Times New Roman'; r.font.size=Pt(10)
        break
# counts later
for para in d.paragraphs:
    pass
d.save(p)
# CITATION
try:
    s=(ROOT/'CITATION.cff').read_text()
    if 'Qiyue' not in s:
        s=s.replace('  - family-names: Li\n    given-names: Yanli','  - family-names: Li\n    given-names: Yanli\n  - family-names: Song\n    given-names: Qiyue')
    (ROOT/'CITATION.cff').write_text(s)
except Exception as e: print('citation',e)
# Zenodo metadata
import json
p=ROOT/'deployment/zenodo_metadata.json'; d=json.load(open(p))
name='Qiyue Song'
if not any(c.get('name')==name for c in d['metadata']['creators']):
    d['metadata']['creators'].append({'name':name,'affiliation':'School of Life Sciences, Shanghai University'})
json.dump(d,open(p,'w'),indent=2)
print('added')
