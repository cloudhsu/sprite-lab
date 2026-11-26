from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parent;paths=[('R015 before',r.parent/'R015/composites/R015-V001/S-F02.png'),('R016 S001',r/'composites/R016-S-V001/S-F02.png'),('R016 S002',r/'composites/R016-S-V002/S-F02.png'),('S002 BODY',r/'formal-layers/R016-S-V002/F02/BODY-old-pauldron-cleared-1254.png')];board=Image.new('RGBA',(1216,680),'#eef2ef')
for i,(label,p) in enumerate(paths):
 im=Image.open(p).convert('RGBA').resize((512,512),Image.Resampling.LANCZOS).crop((200,207,262,267)).resize((496,480),Image.Resampling.NEAREST);x=(i%2)*608;y=(i//2)*340;im.thumbnail((560,310));board.alpha_composite(im,(x,y+25));ImageDraw.Draw(board).text((x+8,y+6),label,fill='#21443d')
board.save(r/'checks/S-F02-join-compare.png')
