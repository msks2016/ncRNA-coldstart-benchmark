# -*- coding: utf-8 -*-
from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path('.')
p=ROOT/'submission_cbio/CurrentBioinformatics_Manuscript.docx'; d=Document(p)
# helpers
repls={
'family and degree splits were below chance for every model (0.0009–0.0032)':'family and degree splits were below chance for every model (0.0009–0.0027)',
'In temporal cold, content and GraphSAGE/MLP exceeded popularity; GraphSAGE/MLP was below popularity under disease-cold evaluation (0.0945 vs 0.1014; difference −0.0087, 95% CI −0.0142 to −0.0036). Label propagation (0.1196) and NCP (0.1175) exceeded popularity only in disease-cold.':'In temporal cold, content and GraphSAGE/MLP exceeded popularity (content difference 0.0048, 95% CI 0.0025–0.0074; GraphSAGE 0.0028, 0.0003–0.0053). GraphSAGE/MLP was below popularity under disease-cold evaluation (0.0945 vs 0.1032; difference −0.0087, 95% CI −0.0142 to −0.0036). Label propagation (0.1196; difference 0.0182, 95% CI 0.0042–0.0325) and NCP (0.1175; 0.0161, 0.0018–0.0311) exceeded popularity only in disease-cold.',
'Popularity remains strong; content and graph models exceed popularity when the ncRNA or family is cold, but neither has a robust disease-cold advantage, while label propagation and NCP exploit disease ontology and exceed popularity only when the disease is cold.':'Popularity remains strong; content and GraphSAGE/MLP exceed popularity only in temporal cold, while family and degree splits are below chance for every model and are not used to support a cold-start advantage. Label propagation and NCP exploit disease ontology and exceed popularity in disease-cold.',
'Section 4.1':'Section 3.1','Section 3.4':'Section 2.4','Section 3.6':'Section 2.6','Section 3.13':'Section 2.11','Section 4.7':'Section 3.7',
'Tables S1 and S2':'Online Resources 1 and 2',
'GraphSAGE/MLP described in Section 2.11':'GraphSAGE/MLP described in Section 2.11',
'0.1014 for type-matched popularity':'0.1032 for type-matched popularity',
'0.0945 vs 0.1014; difference −0.0087':'0.0945 vs 0.1032; difference −0.0087',
'GraphSAGE/MLP exceeded popularity on temporal_2019 (0.0887 versus 0.0859)':'GraphSAGE/MLP exceeded popularity on temporal_2019 (0.0887 versus 0.0859; difference 0.0028, 95% CI 0.0003–0.0053)',
'content exceeded popularity on temporal_2019 (0.0907 versus 0.0859)':'content exceeded popularity on temporal_2019 (0.0907 versus 0.0859; difference 0.0048, 95% CI 0.0025–0.0074)',
'label propagation (0.1196) and NCP (0.1175) exceed popularity on the primary disease-cold split (0.1014)':'label propagation (0.1196; difference 0.0182, 95% CI 0.0042–0.0325) and NCP (0.1175; difference 0.0161, 95% CI 0.0018–0.0311) exceed popularity on the primary disease-cold split (0.1014)',
'Content features are at or below type-matched popularity.':'Content features were close to or below type-matched popularity; lncRNA was above (0.1057 vs 0.1029).',
'We thank Moinul Islam for performing the second coding. We also thank Emdadul Haque, Refat Ferdous, Rean Khan and Abeed Ahmed for their assistance in reading full texts, extracting signature coefficients and verifying the reporting-complete checklist.':'Acknowledgements are provided on the title page.',
'Mohammad Shahinur Karim: Conceptualization, Data curation, Formal analysis, Investigation, Methodology, Software, Validation, Visualization, Writing – original draft. Zhongliang Ma: Supervision, Writing – review & editing. Yanli Li: Validation, Writing – review & editing. Qiyue Song: Validation, Writing – review & editing.':'Author contributions are provided on the title page.',
'The benchmark archive is available at the Zenodo concept DOI https://doi.org/10.5281/zenodo.24195104 and the code is available at https://github.com/msks2016/ncRNA-coldstart-benchmark. Raw HMDD, LncRNADisease, CircR2Disease, miRBase and GENCODE data are not redistributed; only identifiers, derived tables and hashes are released where licences permit.':'The benchmark archive, including code, is available at the Zenodo concept DOI https://doi.org/10.5281/zenodo.24195104. Raw HMDD, LncRNADisease, CircR2Disease, miRBase and GENCODE data are not redistributed; only identifiers, derived tables and hashes are released where licences permit.',
'CI, 95% bootstrap confidence interval (1,000 resamples of diseases; seed 20261112).':'CI, 95% bootstrap confidence interval (1,000 resamples of the 15 fold/seed runs; seed 20261112).',
'0.0032':'0.0027','0.1014':'0.1032',
}
# remove duplicate Availability paragraph before List
for q in list(d.paragraphs):
 if q.text.startswith('The benchmark archive is available at the Zenodo concept DOI') and q._element.getprevious() is not None:
  pass
# do replacements
for q in d.paragraphs:
 t=q.text
 for a,b in repls.items():
  if a in t: t=t.replace(a,b)
 if t!=q.text:
  for r in list(q.runs): r._element.getparent().remove(r._element)
  r=q.add_run(t); r.font.name='Times New Roman'; r.font.size=Pt(10)
# remove duplicate availability: keep only one (after List/etc)
av=[q for q in d.paragraphs if q.text.startswith('The benchmark archive, including code')]
for q in av[1:]: q._element.getparent().remove(q._element)
# table values: GraphSAGE table and baseline table popularity .1014 -> .1032
for ti in [4,5]:
 t=d.tables[ti]
 for row in t.rows:
  if row.cells[0].text.strip() in ['GraphSAGE/MLP','disease_heldout']:
   for c in row.cells:
    if c.text.strip()=='0.1014': c.text='0.1032'
# Add CIs/method sentence to 2.11 if missing
for q in d.paragraphs:
 if q.text.startswith('We evaluated the hand-written GraphSAGE/MLP'):
  # not method
  pass
# append method sentence to paragraph before 2.12? find 2.11 heading and next heading
ps=d.paragraphs
for i,q in enumerate(ps):
 if q.text.strip().startswith('2.11 ') and q.style.name.startswith('Heading'):
  # find next heading
  j=i+1
  while j<len(ps) and not ps[j].style.name.startswith('Heading'): j+=1
  target=ps[j-1]
  if 'resamples' not in target.text:
   r=target.add_run(' For disease-level comparisons, confidence intervals use 1,000 bootstrap resamples of diseases; for the GraphSAGE run-level disease-cold comparison, they use 1,000 resamples of the 15 fold/seed runs.')
   r.font.name='Times New Roman'; r.font.size=Pt(10)
  break
# append context refs to related paragraph
for q in d.paragraphs:
 if q.text.startswith('Related computational approaches include'):
  add=' Implementation followed established software and reporting practice (Harris et al., 2020; Hunter, 2007; McKinney, 2010; Pedregosa et al., 2011; R Core Team, 2026; Virtanen et al., 2020), bootstrap and multiplicity procedures (Efron, 1979; Benjamini and Hochberg, 1995), reporting guidance (Collins et al., 2024) and FAIR data practice (Wilkinson et al., 2016). Graph representation methods (Grover and Leskovec, 2016; Hamilton, 2020; Kipf and Welling, 2016; Mikolov et al., 2013; Perozzi et al., 2014) and reviews (Chen et al., 2017, 2019; Li et al., 2019; Wang et al., 2021) provide further context.'
  r=q.add_run(add); r.font.name='Times New Roman'; r.font.size=Pt(10)
  break
d.save(p); print('patch main')
