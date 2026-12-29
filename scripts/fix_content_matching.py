from docx import Document
from docx.shared import Pt
p='submission_cbio/CurrentBioinformatics_Manuscript.docx'; d=Document(p)
# Table 7 (content) popularity values
pop={'random':'0.0963','family_miRNA':'0.00087','degree_matched':'0.00084','disease_closure':'0.1071','disease_heldout':'0.1021','temporal_2019':'0.0854'}
for row in d.tables[6].rows:
 s=row.cells[0].text.strip()
 if s in pop: row.cells[2].text=pop[s]
# Table 6 GraphSAGE family popularity matched (same to 4 dp) and note
for row in d.tables[5].rows:
 if row.cells[0].text.strip()=='family_miRNA': row.cells[1].text='0.00087'
# text replacements
repls={
'content difference 0.0048, 95% CI 0.0025–0.0074':'content difference 0.0053, 95% CI 0.0034–0.0074',
'The full six-split grid (Table 7) shows that content exceeds popularity in temporal_2019 and random, is at parity on disease-cold (0.1015 versus 0.1014), and is below popularity on disease closure.':'The full six-split grid (Table 7) shows that content exceeds popularity only in temporal_2019 (0.0907 versus 0.0854; difference 0.0053, 95% CI 0.0034–0.0074). It is comparable on random (0.0950 versus 0.0963; difference −0.0011, 95% CI −0.0024 to −0.0000), disease-cold (0.1015 versus 0.1021) and disease closure (0.1071 versus 0.1071).',
'Content exceeds popularity in temporal_2019 and random, is at parity on disease-cold, and is below popularity on disease closure; family_miRNA and degree_matched are below chance for all models.':'Content exceeds popularity only in temporal_2019; it is comparable on random, disease-cold and disease closure. Family_miRNA and degree_matched are below chance for all models.',
'Content beats popularity in temporal/random; LP/NCP win disease-cold.':'Content beats popularity in temporal cold; LP/NCP win disease-cold.',
'Second, type-specific content exceeded popularity in temporal and random cold, was at parity on disease-cold, and was below popularity on closure; in family and degree splits every model was below chance.':'Second, type-specific content exceeded popularity only in temporal cold, was comparable on random, disease-cold and closure; in family and degree splits every model was below chance.',
'Content exceeded popularity on temporal_2019 (0.0907 versus 0.0859) and random (0.0950 versus 0.0938), was at parity on disease-cold, and was below popularity on closure.':'Content exceeded popularity on temporal_2019 (0.0907 versus 0.0854; difference 0.0053, 95% CI 0.0034–0.0074), was comparable on random (0.0950 versus 0.0963; difference −0.0011, 95% CI −0.0011 to −0.0000), disease-cold and closure.',
'GraphSAGE uses its matched 15-run popularity mean (0.1032, Table 5).':'GraphSAGE values use popularity matched over the same runs; disease-cold matched mean is 0.1032 (Table 5).',
}
for q in d.paragraphs:
 t=q.text
 for a,b in repls.items():
  if a in t: t=t.replace(a,b)
 if t!=q.text:
  for r in list(q.runs): r._element.getparent().remove(r._element)
  r=q.add_run(t); r.font.name='Times New Roman'; r.font.size=Pt(10)
d.save(p); print('content matched')
