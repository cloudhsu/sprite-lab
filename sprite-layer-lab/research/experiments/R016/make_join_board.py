"""Same fixed-shoulder crop before/after; no generated artwork or actor shifting."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parent;p=r.parents[2]
font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',18)
selections={'S':'R016-S-V004','SE':'R016-SE-V003'}
board=Image.new('RGBA',(1280,1040),'#eef2ef');draw=ImageDraw.Draw(board)
for row,(d,key) in enumerate([('S','F02'),('SE','F02'),('SE','F03'),('SE','F05')]):
 layout=json.loads((r/f'contracts/layout-{d}.json').read_text(encoding='utf-8'))
 point=next(v for v in layout['frames'] if v['frame']==key)['shoulder_expected_native512'];x,y=point
 crop=(round(x-42),round(y-38),round(x+38),round(y+22))
 for col,(v,label) in enumerate([('R015-V001','修正前 R015'),(selections[d],'獨立肩甲＋保留胸側衣料')]):
  f=(p/'evidence/experiments/R015/composites/R015-V001'/f'{d}-{key}.png') if col==0 else r/f'composites/{v}/{d}-{key}.png'
  im=Image.open(f).convert('RGBA').resize((512,512),Image.Resampling.LANCZOS).crop(crop).resize((320,240),Image.Resampling.NEAREST)
  board.alpha_composite(im,(col*640+150,row*260+18));draw.text((col*640+8,row*260+2),d+'/'+key+' '+label,font=font,fill='#203830')
board.save(r/'checks/S004-SE003-joins-before-after.png')
