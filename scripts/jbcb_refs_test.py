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
 for s,ini in names:
  out.append(s.strip()+' '+ini.replace('.','').replace(' ',''))
 if et: out.append('et al.')
 return ', '.join(out) if out else a
