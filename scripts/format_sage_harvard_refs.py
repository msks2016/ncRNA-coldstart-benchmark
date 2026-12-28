import re
from pathlib import Path
from docx import Document
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'submission_jcb/JCB_Manuscript.docx'; d=Document(p)
ps=d.paragraphs; ri=next(i for i,q in enumerate(ps) if q.text.strip()=='References')
refs=[q for q in ps[ri+1:] if q.text.strip()]
specials={
'Hamilton et al., 2017':"Hamilton, W. L., Ying, R. and Leskovec, J. (2017) 'Inductive representation learning on large graphs', in Advances in Neural Information Processing Systems 30 (NeurIPS 2017), pp. 1024–1034. arXiv:1706.02216.",
'Kipf and Welling, 2017':"Kipf, T. N. and Welling, M. (2017) 'Semi-supervised classification with graph convolutional networks', in International Conference on Learning Representations (ICLR 2017). arXiv:1609.02907.",
'MeSH, 2026':"Medical Subject Headings (MeSH) (2026) Bethesda, MD: U.S. National Library of Medicine. Available at: https://www.nlm.nih.gov/mesh/ (Accessed: 7 November 2026).",
'Abdollahpouri et al., 2019':"Abdollahpouri, H., Burke, R. and Mobasher, B. (2019) 'Managing popularity bias in recommender systems with personalized re-ranking', in Proceedings of the 32nd International FLAIRS Conference, pp. 413–418. arXiv:1901.07555.",
'Schein et al., 2002':"Schein, A. I., Popescul, A., Ungar, L. H. and Pennock, D. M. (2002) 'Methods and metrics for cold-start recommendations', in Proceedings of the 25th Annual International ACM SIGIR Conference on Research and Development in Information Retrieval, pp. 253–260. doi: 10.1145/564376.564421.",
'Hu et al., 2020':"Hu, W., Fey, M., Zitnik, M., Dong, Y., Ren, H. and Liu, B. et al. (2020) 'Open Graph Benchmark: datasets for machine learning on graphs', in Advances in Neural Information Processing Systems 33 (NeurIPS 2020), pp. 22118–22133. arXiv:2005.00687.",
'Kipf and Welling, 2016':"Kipf, T. N. and Welling, M. (2016) 'Variational graph auto-encoders', arXiv:1611.07308.",
'Grover and Leskovec, 2016':"Grover, A. and Leskovec, J. (2016) 'node2vec: scalable feature learning for networks', in Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, pp. 855–864. doi: 10.1145/2939672.2939754.",
'Perozzi et al., 2014':"Perozzi, B., Al-Rfou, R. and Skiena, S. (2014) 'DeepWalk: online learning of social representations', in Proceedings of the 20th ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, pp. 701–710. doi: 10.1145/2623330.2623732.",
'Hamilton, 2020':"Hamilton, W. L. (2020) Graph Representation Learning. San Rafael, CA: Morgan & Claypool. doi: 10.2200/S01045ED1V01Y202009AIM046.",
'Mikolov et al., 2013':"Mikolov, T., Sutskever, I., Chen, K., Corrado, G. and Dean, J. (2013) 'Distributed representations of words and phrases and their compositionality', in Advances in Neural Information Processing Systems 26 (NIPS 2013), pp. 3111–3119. arXiv:1310.4546.",
'McKinney, 2010':"McKinney, W. (2010) 'Data structures for statistical computing in Python', in Proceedings of the 9th Python in Science Conference, pp. 56–61. doi: 10.25080/Majora-92bf1922-00a.",
'R Core Team, 2026':"R Core Team (2026) R: A Language and Environment for Statistical Computing. Vienna: R Foundation for Statistical Computing. Available at: https://www.R-project.org/.",
}
# map labels from previous script (same order logic)
labels={
1:'Bartel, 2004',2:'Esteller, 2011',3:'Mercer et al., 2009',4:'Kristensen et al., 2019',5:'Gutschner and Diederichs, 2012',6:'Cui et al., 2024',7:'Huang et al., 2019b',8:'Li et al., 2014',9:'Bao et al., 2019',10:'Chen et al., 2013',11:'Lin et al., 2024',12:'Fan et al., 2018',13:'Fan et al., 2022',14:'Alaimo et al., 2014',15:'Chen et al., 2016',16:'Lan et al., 2017',17:'Li et al., 2020',18:'Lu et al., 2018',19:'Wang et al., 2019',20:'Wei and Liu, 2020',21:'Candès and Recht, 2009',22:'Lü and Zhou, 2011',23:'Hamilton et al., 2017',24:'Kipf and Welling, 2017',25:'Zhou et al., 2020',26:'Huang et al., 2022',27:'Huang et al., 2019a',28:'MeSH, 2026',29:'Schriml et al., 2022',30:'Abdollahpouri et al., 2019',31:'Schein et al., 2002',32:'Kapoor and Narayanan, 2023',33:'Kaufman et al., 2012',34:'Collins et al., 2015',35:'Dwivedi et al., 2023',36:'Hu et al., 2020',37:'Wolff et al., 2019',38:'Kipf and Welling, 2016',39:'Grover and Leskovec, 2016',40:'Perozzi et al., 2014',41:'Hamilton, 2020',42:'Mikolov et al., 2013',43:'Li et al., 2019',44:'Collins et al., 2024',45:'Wilkinson et al., 2016',46:'Chen et al., 2017',47:'Chen et al., 2019',48:'Wang et al., 2021',49:'Kozomara et al., 2019',50:'Mudge et al., 2025',51:'Seal et al., 2023',52:'Golub and Reinsch, 1970',53:'Efron, 1979',54:'Benjamini and Hochberg, 1995',55:'Harris et al., 2020',56:'McKinney, 2010',57:'Pedregosa et al., 2011',58:'Virtanen et al., 2020',59:'R Core Team, 2026',60:'Hunter, 2007',61:'Zhou et al., 2003',62:'Gu et al., 2016'}
# find labels for ref paragraphs by first surname+year in text; we can use order from current sorted list with known mapping by first author
# Build a helper to match current ref text to label by known first token/author/year
by_label={}
for lab,txt in []: pass
# Current refs are sorted; match using first author surname and year in parentheses or trailing year
for q in refs:
    t=q.text.strip()
    # find label whose first token matches first surname and year
    best=None
    for n,lab in labels.items():
        surname=lab.split(',')[0].split(' and ')[0].split(' et al')[0]
        year=re.search(r'(19|20)\d{2}[a-z]?',lab).group(0) if re.search(r'(19|20)\d{2}',lab) else ''
        if t.startswith(surname) and year and year[:4] in t:
            best=lab; break
    if best: by_label[best]=t
    else: print('NO LABEL',t[:80])
def fmt_authors(auth):
    auth=auth.strip()
    if 'et al' in auth:
        parts=[x.strip() for x in auth.split(',') if x.strip() and 'et al' not in x]
        out=[]
        for x in parts[:3]:
            m=re.match(r'(.+?) ([A-Z]{1,3})$',x)
            out.append(f'{m.group(1)}, '+ ' '.join(m.group(2)) + '.' if m else x)
        return ', '.join(out)+' et al.'
    parts=[x.strip() for x in auth.split(',')]
    out=[]
    for x in parts:
        m=re.match(r'(.+?) ([A-Z]{1,3})$',x)
        out.append(f'{m.group(1)}, '+ ' '.join(m.group(2)) + '.' if m else x)
    if len(out)==1: return out[0]
    if len(out)==2: return out[0]+' and '+out[1]
    return ', '.join(out[:-1])+', and '+out[-1]
def fmt_entry(lab,t):
    if lab in specials: return specials[lab]
    m=re.match(r'^(.*?) \(((?:19|20)\d{2}[a-z]?)\) (.*)$',t)
    if not m:
        # no parenthetical year: leave
        return t
    auth,year,rest=m.group(1),m.group(2),m.group(3)
    # title until '. ' followed by journal with digit; use first '. '
    m2=re.match(r'^(.*?)\. (.+?) (\d+)(?:\(([^)]+)\))?:([^\.]+)\.\s*(.*)$',rest)
    if not m2:
        return f'{fmt_authors(auth)} ({year}) {rest}'
    title,journal,vol,issue,pages,doi=m2.groups()
    doi=re.sub(r'^https?://doi.org/','',doi).strip()
    volpart=vol+(f'({issue})' if issue else '')
    out=f"{fmt_authors(auth)} ({year}) '{title}', {journal}, {volpart}, pp. {pages}."
    if doi: out+=f' doi: {doi}'
    return out
# replace ref paragraph texts
for q in refs:
    t=q.text.strip(); lab=None
    for n,l in labels.items():
        surname=l.split(',')[0].split(' and ')[0].split(' et al')[0]
        yy=re.search(r'(19|20)\d{2}',l).group(0)
        if t.startswith(surname) and yy in t: lab=l; break
    if lab is None: continue
    new=fmt_entry(lab,t)
    for r in list(q.runs): r._element.getparent().remove(r._element)
    r=q.add_run(new); r.font.name='Times New Roman'
d.save(p); print('formatted refs')
