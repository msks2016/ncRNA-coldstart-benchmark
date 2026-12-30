import re, json
from pathlib import Path
from docx import Document
D=Document('submission_cbio/CurrentBioinformatics_Manuscript.docx')
PS=[p.text for p in D.paragraphs]
REFS=[p for p in PS[PS.index('References')+1:] if p.strip()]
def parse_names(a):
    names=re.findall(r'([A-Za-zÀ-ÿ][^,]*?),\s*((?:[A-Z]\.(?:-[A-Z]\.)?\s*)+[A-Z]?\.?)',a)
    out=[]
    for s,ini in names:
        s=s.strip(); s=re.sub(r'^and\s+','',s,flags=re.I).strip()
        if s and s.lower()!='and': out.append((s,ini.strip()))
    return out
def label(r):
    if r.startswith('Medical Subject Headings'): return 'MeSH, 2026'
    if r.startswith('R Core Team'): return 'R Core Team, 2026'
    y=re.search(r'\((\d{4})([a-z]?)\)',r)
    if not y: return None
    yr=y.group(1)+y.group(2); head=r[:y.start()].strip()
    if 'et al' in head:
        first=re.match(r'([^,]+),',head); return first.group(1).strip()+' et al., '+yr
    names=parse_names(head)
    if len(names)>=2:
        if len(names)>2: return f'{names[0][0]} et al., {yr}'
        return f'{names[0][0]} and {names[1][0]}, {yr}'
    if len(names)==1: return f'{names[0][0]}, {yr}'
    return head.split(',')[0].strip()+', '+yr
def authors(a):
    if a.startswith('Medical Subject Headings'): return 'Medical Subject Headings (MeSH)'
    if a.startswith('R Core Team'): return 'R Core Team'
    names=parse_names(a); out=[s+' '+ini.replace('.','').replace(' ','') for s,ini in names]
    if 'et al' in a: out.append('et al.')
    return ', '.join(out) if out else a.strip()
def fmt(r):
    if r.startswith('Medical Subject Headings'):
        return 'Medical Subject Headings (MeSH), U.S. National Library of Medicine, Bethesda, MD, 2026, https://www.nlm.nih.gov/mesh/ (accessed 7 November 2026).'
    if r.startswith('R Core Team'):
        return 'R Core Team, R: A Language and Environment for Statistical Computing, R Foundation for Statistical Computing, Vienna, 2026, https://www.R-project.org/.'
    y=re.search(r'\((\d{4})([a-z]?)\)',r)
    if not y: return r
    yr=y.group(1)+y.group(2); head=r[:y.start()].strip(); rest=r[y.end():].strip()
    m=re.match(r"^'(.*?)',\s*(.*)$", rest)
    if m: title=m.group(1).rstrip('.'); src=m.group(2).rstrip('.')
    else:
        m2=re.match(r'^(.*?)\.\s*(.*)$',rest); title=(m2.group(1) if m2 else rest).rstrip('.'); src=m2.group(2) if m2 else ''
    arx=re.search(r'arXiv:([^\s]+)',src); doi=re.search(r'doi:\s*(\S+)',src)
    src=re.sub(r'\.?\s*doi:\s*\S+\.?$','',src).strip(); src=re.sub(r'\.?\s*arXiv:\S+\.?$','',src).strip()
    if src.startswith('in '):
        sm=re.match(r'^(.*?),\s*pp\.\s*([^\.]+)$',src)
        out=f'{authors(head)}, {title}, {sm.group(1)}, pp. {sm.group(2)}, {yr}' if sm else f'{authors(head)}, {title}, {src}, {yr}'
    elif not src: out=f'{authors(head)}, {title}, {yr}'
    else:
        sm=re.match(r'^(.*?),\s*pp\.\s*([^\.]+)$',src)
        if sm:
            journal=sm.group(1)
            if ', ' in journal: journal=journal.replace(', ', ' ',1)
            source=f'{journal}:{sm.group(2)}'
        else: source=src.replace(', ', ' ',1)
        out=f'{authors(head)}, {title}, {source}, {yr}'
    if arx: out += f', arXiv:{arx.group(1)}'
    elif doi: out += f', https://doi.org/{doi.group(1)}'
    return out.rstrip('.')+'.'
labels={}
for r in REFS:
    l=label(r)
    if l: labels[l]=r
print('labels',len(labels))
start=PS.index('1. Introduction'); end=PS.index('References'); body=PS[start:end]
order=[]; num={}
def add_labels(parts):
    nums=[]
    for l in parts:
        if l not in labels: return None
        if l not in num: order.append(l); num[l]=len(order)
        nums.append(num[l])
    return nums
for text in body:
    # software group citation order
    if 'NumPy, Harris et al., 2020' in text:
        add_labels(['Harris et al., 2020','McKinney, 2010','Virtanen et al., 2020','Pedregosa et al., 2011','Hunter, 2007','R Core Team, 2026'])
    for m in re.finditer(r'\(([^()]*?)\)',text):
        group=m.group(1)
        if 'accessed 7' in group or '1,000 resamples' in group: continue
        parts=[x.strip() for x in group.split(';')]
        exp=[]
        for p in parts:
            mm=re.match(r'^(.*?),\s*((?:19|20)\d\d[a-z]?),\s*((?:19|20)\d\d[a-z]?)$',p)
            if mm:
                exp.append(mm.group(1)+', '+mm.group(2)); exp.append(mm.group(1)+', '+mm.group(3))
            else: exp.append(p)
        if all(x in labels for x in exp): add_labels(exp)
print('order',len(order),'missing',len(labels)-len(order))
print('first',order[:10])
out={'labels':labels,'order':order,'num':num,'refs':{l:fmt(labels[l]) for l in order}}
Path('jbcb_refs.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
print('sample refs')
for l in order[:8]: print(num[l],out['refs'][l])
