# -*- coding: utf-8 -*-
from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'submission_cbio/CurrentBioinformatics_Manuscript.docx'; d=Document(p)
# extract sections to supplement doc
sup=Document(); sup.add_heading('Supplementary details removed from the main text for length',level=1)

# copy Related work to supplement
ps=d.paragraphs
s=next(i for i,q in enumerate(ps) if q.text.strip()=='2. Related work'); e=next(i for i,q in enumerate(ps) if q.text.strip()=='3. Materials and methods')
for q in ps[s:e]:
    sup.add_paragraph(q.text)
# copy 5.2-5.10 to supplement
s=next(i for i,q in enumerate(ps) if q.text.strip().startswith('5.2 ')); e=next(i for i,q in enumerate(ps) if q.text.strip()=='6. Limitations')
for q in ps[s:e]: sup.add_paragraph(q.text)
# copy 3.13 to supplement
s=next(i for i,q in enumerate(ps) if q.text.strip().startswith('3.13 ')); e=next(i for i,q in enumerate(ps) if q.text.strip()=='4. Results')
for q in ps[s:e]: sup.add_paragraph(q.text)
sup.save(ROOT/'submission_cbio/CurrentBioinformatics_Supplementary_Details.docx')
# remove sections from main
for startp,endp in [('2. Related work','3. Materials and methods'),('5.2 ','6. Limitations'),('3.13 ','4. Results')]:
    ps=d.paragraphs
    s=next((i for i,q in enumerate(ps) if q.text.strip().startswith(startp)),None)
    e=next((i for i,q in enumerate(ps) if q.text.strip().startswith(endp)),None)
    if s is not None and e is not None and e>s:
        for q in list(ps[s:e]): q._element.getparent().remove(q._element)
# renumber headings 3->2, 4->3, 5->4, 6->5, 7->6 and subheads
import re
for q in d.paragraphs:
    if q.style.name.startswith('Heading') and re.match(r'^[3-7]\.',q.text):
        m=re.match(r'^([3-7])(.*)',q.text); q.runs[0].text=str(int(m.group(1))-1)+m.group(2) if q.runs else q.text
# Add short related-work paragraph at end of Introduction (before 2. Methods)
ps=d.paragraphs
intro_end=next(i for i,q in enumerate(ps) if q.text.strip()=='2. Materials and methods')
new=d.add_paragraph()
ps[intro_end]._p.addprevious(new._p)
r=new.add_run('Related computational approaches include gradient-boosting and network methods for miRNA–disease prediction (Chen et al., 2018; Chen, 2015), deep-belief and graph-attention models for lncRNA–disease prediction (Madhavan and Gopakumar, 2021; Wang and Zhong, 2022; Yang and Li, 2021; Kim and Ha, 2025; Du et al., 2022), and matrix-completion, ensemble and graph methods for circRNA–disease prediction (Zuo et al., 2021; Deepthi and Jereesh, 2020; Niu et al., 2024; Nourbakhsh et al., 2026). Reviews of these areas are available (Jiang and Zhu, 2020; Shen et al., 2026). These methods motivate the baselines evaluated here.')
r.font.name='Times New Roman'; r.font.size=Pt(10)
# Add 13 references to reference list; append entries and sort
refs='''Chen, X. (2015) 'KATZLDA: KATZ measure for the lncRNA-disease association prediction', Scientific Reports, 5, pp. 16840. doi: 10.1038/srep16840.
Chen, X., Huang, L., Xie, D. and Zhao, Q. (2018) 'EGBMMDA: extreme gradient boosting machine for miRNA-disease association prediction', Cell Death & Disease, 9(1), pp. 3. doi: 10.1038/s41419-017-0003-x.
Deepthi, K. and Jereesh, A. S. (2020) 'An ensemble approach for CircRNA-disease association prediction based on autoencoder and deep neural network', Gene, 762, pp. 145040. doi: 10.1016/j.gene.2020.145040.
Du, X.-X., Liu, Y., Wang, B. and Zhang, J.-F. (2022) 'lncRNA-disease association prediction method based on the nearest neighbor matrix completion model', Scientific Reports, 12(1), pp. 21556. doi: 10.1038/s41598-022-25730-0.
Jiang, L. and Zhu, J. (2020) 'Review of miRNA-disease association prediction', Current Protein & Peptide Science, 21(11), pp. 1044-1053. doi: 10.2174/1389203721666200210102751.
Kim, K. and Ha, J. (2025) 'GMFLDA: improved prediction of lncRNA-disease association via graph convolutional network', IEEE Access, 13, pp. 85330-85341. doi: 10.1109/ACCESS.2025.3568461.
Madhavan, M. and Gopakumar, G. (2021) 'DBNLDA: deep belief network based representation learning for lncRNA-disease association prediction', Applied Intelligence, 52(5), pp. 5342-5352. doi: 10.1007/s10489-021-02675-x.
Niu, M., Chen, Y., Wang, C. and Zou, Q. (2024) 'Computational approaches for circRNA-disease association prediction: a review', Frontiers of Computer Science, 19(4), pp. 194904. doi: 10.1007/s11704-024-40060-2.
Nourbakhsh, Z., Mosleh, M. and Habibi, N. (2026) 'Combining GraphSAGE and genetic algorithm for CircRNA-disease association prediction', Biomedical Signal Processing and Control, 114, pp. 109365. doi: 10.1016/j.bspc.2025.109365.
Shen, Z., Qu, K. Y., Wang, S. and Bao, W. (2026) 'Knowledge graph in circRNA-disease association prediction: a review', Current Bioinformatics, 21. doi: 10.2174/01157489362148260721053216.
Wang, L. and Zhong, C. (2022) 'gGATLDA: lncRNA-disease association prediction based on graph-level graph attention network', BMC Bioinformatics, 23(1), pp. 513. doi: 10.1186/s12859-021-04548-z.
Yang, Q. and Li, X. (2021) 'BiGAN: lncRNA-disease association prediction based on bidirectional generative adversarial network', BMC Bioinformatics, 22(1), pp. 369. doi: 10.1186/s12859-021-04273-7.
Zuo, Z.-L., Cao, R.-F., Wei, P.-J. and Xia, J.-F. (2021) 'Double matrix completion for circRNA-disease association prediction', BMC Bioinformatics, 22(1), pp. 306. doi: 10.1186/s12859-021-04231-3.'''
ps=d.paragraphs; ref_i=next(i for i,q in enumerate(ps) if q.text.strip()=='References')
# existing refs
old=[q.text.strip() for q in ps[ref_i+1:] if q.text.strip()]
new_refs=old+refs.split('\n')
new_refs.sort(key=lambda x:x.lower())
for q in list(ps[ref_i+1:]): q._element.getparent().remove(q._element)
anchor=ps[ref_i]
for txt in new_refs:
    new=d.add_paragraph(txt); anchor._p.addnext(new._p); anchor=new
    for r in new.runs: r.font.name='Times New Roman'; r.font.size=Pt(10)
d.save(p); print('refs',len(new_refs))
