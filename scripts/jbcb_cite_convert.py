import re,json
from pathlib import Path
from docx import Document
J=json.load(open('jbcb_refs.json')); labels=J['labels']; num=J['num']
D=Document('submission_cbio/CurrentBioinformatics_Manuscript.docx'); ps=[p.text for p in D.paragraphs]
body=ps[ps.index('1. Introduction'):ps.index('References')]
# special software sentence
sw_old='Analyses used Python (NumPy, Harris et al., 2020; pandas, McKinney, 2010; SciPy, Virtanen et al., 2020; scikit-learn, Pedregosa et al., 2011; Matplotlib, Hunter, 2007) and base R (R Core Team, 2026).'
sw_labels=['Harris et al., 2020','McKinney, 2010','Virtanen et al., 2020','Pedregosa et al., 2011','Hunter, 2007','R Core Team, 2026']
sw='{{CITE:'+','.join(str(num[l]) for l in sw_labels)+'}}'
# expand Chen 2017, 2019
def expand_parts(parts):
    exp=[]
    for p in parts:
        mm=re.match(r'^(.*?),\s*((?:19|20)\d\d[a-z]?),\s*((?:19|20)\d\d[a-z]?)$',p)
        if mm:
            exp.append(mm.group(1)+', '+mm.group(2)); exp.append(mm.group(1)+', '+mm.group(3))
        else: exp.append(p)
    return exp

def convert(text):
    text=text.replace(sw_old,'Analyses used Python with NumPy, pandas, SciPy, scikit-learn and Matplotlib, and base R.'+sw)
    # process from right to left
    matches=list(re.finditer(r'\(([^()]*?)\)',text))
    for m in reversed(matches):
        group=m.group(1)
        if 'accessed 7' in group or '1,000 resamples' in group: continue
        parts=[x.strip() for x in group.split(';')]
        exp=expand_parts(parts)
        if not all(x in labels for x in exp): continue
        nums=','.join(str(num[x]) for x in exp)
        marker='{{CITE:'+nums+'}}'
        s,e=m.start(),m.end()
        # move marker after immediate punctuation
        nxt=text[e:e+1]
        if nxt in '.,;:!?':
            text=text[:s]+nxt+marker+text[e+1:]
        else:
            text=text[:s]+marker+text[e:]
    return text
out=[]
for p in D.paragraphs[ps.index('1. Introduction'):ps.index('References')]:
    out.append({'style':p.style.name,'text':convert(p.text)})
Path('jbcb_body.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
# check remaining author-year citations
remain=[]
for o in out:
    for m in re.finditer(r'\((?:[^()]*?)\b(?:19|20)\d\d[a-z]?[^()]*?\)',o['text']):
        remain.append(m.group(0))
print('remaining',len(remain),remain[:20])
print('markers',sum(o['text'].count('{{CITE:') for o in out))
print('body chars',sum(len(o['text']) for o in out))
