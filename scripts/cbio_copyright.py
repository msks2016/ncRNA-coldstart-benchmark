from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT=Path(__file__).resolve().parents[1]
d=Document()
d.add_heading('Copyright Letter',level=1)
paras=[
'Current Bioinformatics',
'28 December 2026',
'To: Editorial Office, Current Bioinformatics',
'Manuscript title: “Cold-Start Generalization in ncRNA–Disease Prediction: A Leakage-Free, Chance-Aware Benchmark”',
'Authors: Mohammad Shahinur Karim, Zhongliang Ma, Yanli Li and Qiyue Song',
'Dear Editor,',
'We confirm that the above manuscript is our original work, has not been published previously, and is not under consideration for publication elsewhere. All authors have read and approved the submitted version and agree to its submission to Current Bioinformatics.',
'We confirm that all authors meet the authorship criteria and that no person eligible for authorship has been omitted. The authors declare no conflict of interest. The study used only publicly available, de-identified data and did not require ethical approval or informed consent.',
'We confirm that no copyrighted material from third parties is reproduced without permission. The code and derived data are available at https://github.com/msks2016/ncRNA-coldstart-benchmark and https://doi.org/10.5281/zenodo.24195104. The authors used DeepSeek and Claude AI for code debugging, grammar correction and language refinement, and take full responsibility for the content.',
'We agree to the copyright terms of Bentham Science Publishers if the manuscript is accepted for publication.',
'Sincerely,',
'Mohammad Shahinur Karim (corresponding author)',
'Lab of ncRNA and Cancer, School of Life Sciences, Shanghai University, Shanghai 200444, China',
'E-mail: mskarim@shu.edu.cn',
'Signature: __________________________     Date: __________________'
]
for t in paras:
 p=d.add_paragraph(t)
 for r in p.runs: r.font.name='Times New Roman'; r.font.size=Pt(11)
d.save(ROOT/'submission_cbio/CurrentBioinformatics_Copyright_Letter.docx')
print('copyright')
