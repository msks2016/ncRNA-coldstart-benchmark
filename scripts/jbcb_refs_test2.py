import re
from docx import Document
D=Document('submission_cbio/CurrentBioinformatics_Manuscript.docx')
ps=[p.text for p in D.paragraphs]
refs=[p for p in ps[ps.index('References')+1:] if p.strip()]
def label(r):
 if r.startswith('Medical Subject Headings'): return 'MeSH, 2026'
 if r.startswith('R Core Team'): return 'R Core Team, 2026'
 y=re.search(r'\((\d{4})([a-z]?)\)',r)
 if not y: return None
 yr=y.group(1)+y.group(2); head=r[:y.start()].strip()
 if 'et al' in head:
  first=re.match(r'([^,]+),',head); return first.group(1).strip()+' et al., '+yr
 names=re.findall(r'([A-Za-zÀ-ÿ][^,]*?),\s*((?:[A-Z]\.\s*)+[A-Z]?\.?)',head)
 if len(names)>=2:
  if len(names)>2: return f'{names[0][0].strip()} et al., {yr}'
  return f'{names[0][0].strip()} and {names[1][0].strip()}, {yr}'
 if len(names)==1: return f'{names[0][0].strip()}, {yr}'
 return head.split(',')[0].strip()+', '+yr
def authors(a):
 if a.startswith('Medical Subject Headings'): return 'Medical Subject Headings (MeSH)'
 if a.startswith('R Core Team'): return 'R Core Team'
 et='et al' in a
 names=re.findall(r'([A-Za-zÀ-ÿ][^,]*?),\s*((?:[A-Z]\.\s*)+[A-Z]?\.?)',a)
 out=[]
 for s,ini in names: out.append(s.strip()+' '+ini.replace('.','').replace(' ',''))
 if et: out.append('et al.')
 return ', '.join(out) if out else a

def fmt(r):
 if r.startswith('Medical Subject Headings'):
  return 'Medical Subject Headings (MeSH), U.S. National Library of Medicine, Bethesda, MD, 2026, https://www.nlm.nih.gov/mesh/ (accessed 7 November 2026).'
 if r.startswith('R Core Team'):
  return 'R Core Team, R: A Language and Environment for Statistical Computing, R Foundation for Statistical Computing, Vienna, 2026, https://www.R-project.org/.'
 y=re.search(r'\((\d{4})([a-z]?)\)',r); yr=y.group(1)+y.group(2); head=r[:y.start()].strip()
 rest=r[y.end():].strip()
 # quoted title
 m=re.match(r"^'(.*?)',\s*(.*)$", rest)
 if m:
  title=m.group(1).rstrip('.'); src=m.group(2).rstrip('.')
 else:
  # book or no quote
  m2=re.match(r'^(.*?)\.\s*(.*)$',rest)
  title=(m2.group(1) if m2 else rest).rstrip('.'); src=m2.group(2) if m2 else ''
 # extract doi/arxiv from src
 arx=re.search(r'arXiv:([^\s.]+)',src); doi=re.search(r'doi:\s*(\S+)',src)
 # remove trailing doi/arxiv from src
 src=re.sub(r'\.?\s*doi:\s*\S+\.?$','',src).strip()
 src=re.sub(r'\.?\s*arXiv:\S+\.?$','',src).strip()
 year_tail=yr
 extra=''
 if src.startswith('in '):
  # conference
  sm=re.match(r'^(.*?),\s*pp\.\s*([^\.]+)$',src)
  if sm: source=sm.group(1); pages=sm.group(2); out=f'{authors(head)}, {title}, {source}, pp. {pages}, {year_tail}'
  else: out=f'{authors(head)}, {title}, {src}, {year_tail}'
 elif src.startswith('Advances in ') or src.startswith('International Conference'):
  sm=re.match(r'^(.*?),\s*pp\.\s*([^\.]+)$',src)
  if sm: out=f'{authors(head)}, {title}, in {sm.group(1)}, pp. {sm.group(2)}, {year_tail}'
  else: out=f'{authors(head)}, {title}, in {src}, {year_tail}'
 elif not src:
  out=f'{authors(head)}, {title}, {year_tail}'
 else:
  sm=re.match(r'^(.*?),\s*pp\.\s*([^\.]+)$',src)
  if sm:
   journal, rest2=sm.group(1).split(', ',1) if ', ' in sm.group(1) else (sm.group(1),'')
   vol=rest2.strip()
   source=f'{journal} {vol}:{sm.group(2)}' if vol else f'{journal}:{sm.group(2)}'
  else:
   source=src.replace(', ', ' ',1)
  out=f'{authors(head)}, {title}, {source}, {year_tail}'
 if arx: out += f', arXiv:{arx.group(1)}'
 elif doi: out += f', https://doi.org/{doi.group(1)}'
 return out.rstrip('.')+'.'
for r in refs[:12]: print('LABEL',label(r)); print(fmt(r))
