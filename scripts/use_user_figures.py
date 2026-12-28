from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import shutil
from matplotlib import font_manager
ROOT=Path(__file__).resolve().parents[1]
GA_SRC=Path('/Users/apple/.dsh/attachments/v1/objects/ca/ca20ff51cfb763cc200788915b444eb70060bb4c809b118719dc41ca544b79b1')
FIG1_SRC=Path('/Users/apple/.dsh/attachments/v1/objects/94/9486d6c19f368ff36db8c478bba22988e4df8b018ca791e3a5278821e93f62e0')
# GA edit bottom right line
im=Image.open(GA_SRC).convert('RGB')
d=ImageDraw.Draw(im)
# white out old content line (approx bottom of right panel)
d.rectangle([(825,575),(1315,615)],fill=(255,255,255))
font_path=font_manager.findfont('DejaVu Sans')
font=ImageFont.truetype(font_path,15)
d.text((840,585),'Content wins ncRNA-cold; parity on disease-cold',fill=(35,35,35),font=font)
im.save(ROOT/'submission_jcb/JCB_Graphical_Abstract.png')
im.save(ROOT/'submission_jcb/JCB_Graphical_Abstract.tiff',dpi=(600,600),compression='tiff_lzw')
# Fig1 convert
fig=Image.open(FIG1_SRC).convert('RGB')
fig.save(ROOT/'submission_jcb/Figures/Fig1.tiff',dpi=(600,600),compression='tiff_lzw')
fig.save(ROOT/'submission_jcb/Fig1_user.png')
print('GA',im.size,'Fig1',fig.size)
