import re
from pathlib import Path
from docx import Document
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'submission_jcb/JCB_Manuscript.docx'; d=Document(p)
labels={
1:'Bartel, 2004',2:'Esteller, 2011',3:'Mercer et al., 2009',4:'Kristensen et al., 2019',5:'Gutschner and Diederichs, 2012',6:'Cui et al., 2024',7:'Huang et al., 2019b',8:'Li et al., 2014',9:'Bao et al., 2019',10:'Chen et al., 2013',11:'Lin et al., 2024',12:'Fan et al., 2018',13:'Fan et al., 2022',14:'Alaimo et al., 2014',15:'Chen et al., 2016',16:'Lan et al., 2017',17:'Li et al., 2020',18:'Lu et al., 2018',19:'Wang et al., 2019',20:'Wei and Liu, 2020',21:'Candès and Recht, 2009',22:'Lü and Zhou, 2011',23:'Hamilton et al., 2017',24:'Kipf and Welling, 2017',25:'Zhou et al., 2020',26:'Huang et al., 2022',27:'Huang et al., 2019a',28:'MeSH, 2026',29:'Schriml et al., 2022',30:'Abdollahpouri et al., 2019',31:'Schein et al., 2002',32:'Kapoor and Narayanan, 2023',33:'Kaufman et al., 2012',34:'Collins et al., 2015',35:'Dwivedi et al., 2023',36:'Hu et al., 2020',37:'Wolff et al., 2019',38:'Kipf and Welling, 2016',39:'Grover and Leskovec, 2016',40:'Perozzi et al., 2014',41:'Hamilton, 2020',42:'Mikolov et al., 2013',43:'Li et al., 2019',44:'Collins et al., 2024',45:'Wilkinson et al., 2016',46:'Chen et al., 2017',47:'Chen et al., 2019',48:'Wang et al., 2021',49:'Kozomara et al., 2019',50:'Mudge et al., 2025',51:'Seal et al., 2023',52:'Golub and Reinsch, 1970',53:'Efron, 1979',54:'Benjamini and Hochberg, 1995',55:'Harris et al., 2020',56:'McKinney, 2010',57:'Pedregosa et al., 2011',58:'Virtanen et al., 2020',59:'R Core Team, 2026',60:'Hunter, 2007',61:'Zhou et al., 2003',62:'Gu et al., 2016'}
# replace citations in paragraphs before references
ps=d.paragraphs
ref_i=next(i for i,q in enumerate(ps) if q.text.strip()=='References')
pat=re.compile(r'\[([0-9][0-9,\-– ]*)\]')
def conv(m):
    nums=[]
    for part in m.group(1).replace(' ','').split(','):
        if '-' in part or '–' in part:
            a,b=re.split(r'[-–]',part); nums += list(range(int(a),int(b)+1))
        else: nums.append(int(part))
    labs=sorted(labels.get(n,f'[{n}]') for n in nums)
    return '('+'; '.join(labs)+')'
for q in ps[:ref_i]:
    if '[' in q.text:
        for run in q.runs:
            if '[' in run.text: run.text=pat.sub(conv,run.text)
for t in d.tables:
    for row in t.rows:
        for cell in row.cells:
            for q in cell.paragraphs:
                for run in q.runs:
                    if '[' in run.text: run.text=pat.sub(conv,run.text)
# reference list: strip numbers and sort
refs=[]
for q in ps[ref_i+1:]:
    txt=q.text.strip()
    if not txt: continue
    m=re.match(r'^(\d+)\.\s*(.*)$',txt)
    if not m: continue
    n=int(m.group(1)); refs.append((labels[n],m.group(2)))
refs.sort(key=lambda x:x[0].lower())
# remove old ref paragraphs after heading (keeping any after? only refs)
for q in list(ps[ref_i+1:]):
    q._element.getparent().remove(q._element)
# insert new refs after heading
anchor=ps[ref_i]
for lab,txt in refs:
    new=d.add_paragraph(txt)
    anchor._p.addnext(new._p)
    anchor=new
    for r in new.runs: r.font.name='Times New Roman'; r.font.size=None
# clean up authors formatting minimally
for lab,txt in []: pass
d.save(p)
print('refs converted',len(refs))
