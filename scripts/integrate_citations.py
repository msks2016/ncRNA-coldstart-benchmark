from docx import Document
from docx.shared import Pt
p='submission_cbio/CurrentBioinformatics_Manuscript.docx'; d=Document(p)
# remove old block paragraph
for q in list(d.paragraphs):
 if q.text.startswith('Related computational approaches include'):
  q._element.getparent().remove(q._element)
# add reviews to intro para about computational methods
for q in d.paragraphs:
 if q.text.startswith('Computational prediction methods have developed'):
  r=q.add_run(' Reviews of computational ncRNA–disease prediction are available (Chen et al., 2017, 2019; Li et al., 2019; Wang et al., 2021).')
  r.font.name='Times New Roman'; r.font.size=Pt(10)
  break
# add implementation and alternative graph methods to 2.11 paragraph
for q in d.paragraphs:
 if q.text.startswith('The graph model is a hand-written GraphSAGE/MLP'):
  r=q.add_run(' Analyses used Python (NumPy, Harris et al., 2020; pandas, McKinney, 2010; SciPy, Virtanen et al., 2020; scikit-learn, Pedregosa et al., 2011; Matplotlib, Hunter, 2007) and base R (R Core Team, 2026). Bootstrap intervals followed Efron (1979); no multiplicity correction was applied (Benjamini and Hochberg, 1995). Reporting followed TRIPOD+AI (Collins et al., 2024), and data and code follow FAIR principles (Wilkinson et al., 2016). We did not use node2vec, DeepWalk, word2vec or variational graph autoencoders (Grover and Leskovec, 2016; Hamilton, 2020; Kipf and Welling, 2016; Mikolov et al., 2013; Perozzi et al., 2014).')
  r.font.name='Times New Roman'; r.font.size=Pt(10)
  break
d.save(p); print('citations integrated')
