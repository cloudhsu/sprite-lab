from pathlib import Path
import json,sys
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parent;p=r.parents[2];d,version,key=sys.argv[1:]
row=next(v for v in json.loads((r/f'contracts/layout-{d}.json').read_text(encoding='utf-8'))['frames'] if v['frame']==key);x,y=row['shoulder_expected_native512'];crop=(round(x-48),round(y-48),round(x+48),round(y+48))
base=r/f'formal-layers/{version}/{key}'
items=[('before',p/row['baseline_image']),('after',r/f'composites/{version}/{d}-{key}.png'),('complete cap',base/'PAULDRON-and-socket-complete512.png'),('metal',base/'NEW-PAULDRON-above-sleeve-1254.png'),('scope',base/'cap-visible-scope-mask512.png'),('head protect',base/'protected-head-mask512.png'),('BODY cleared',base/'BODY-old-pauldron-cleared-1254.png'),('old cap mask',base/'BODY-old-plate-erased-mask512.png'),('socket',base/'SHOULDER-SOCKET-below-sleeve-1254.png')]
board=Image.new('RGBA',(864,960),'#a5c6b1');font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',18)
for i,(label,file) in enumerate(items):
 im=Image.open(file).convert('RGBA').resize((512,512),Image.Resampling.LANCZOS).crop(crop).resize((288,288),Image.Resampling.NEAREST);x0=(i%3)*288;y0=(i//3)*320;board.alpha_composite(im,(x0,y0+28));ImageDraw.Draw(board).text((x0+5,y0+3),d+' '+key+' '+label,font=font,fill='#10251b')
board.save(r/f'checks/{version}-{key}-layers.png')
