"""P001 technical diagram from real projected points, never generated character art."""
from pathlib import Path
import hashlib
import io
import json
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
source=APP/'evidence/experiments/R001/inputs/projected-joints.json'
points=json.loads(source.read_text(encoding='utf-8'))['projected_joints']
xy={name:tuple(v*1254/512 for v in point) for name,point in points.items()}


def mapped(name):
    x,y=xy[name]
    return 80+(x-680)*3,60+(y-600)*3


diagram=Image.new('RGBA',(1000,700),'#eef3ea')
draw=ImageDraw.Draw(diagram)
for chain,color in [(['Rshoulder','Relbow','Rwrist'],'#cc4058'),(['Lshoulder','Lelbow','Lwrist'],'#1765bf'),(['pommel','guard'],'#ad7b15')]:
    coordinates=[mapped(name) for name in chain]
    draw.line(coordinates,fill=color,width=13)
    for x,y in coordinates:
        draw.ellipse((x-10,y-10,x+10,y+10),fill=color,outline='white',width=2)
face=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',48)
small=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',31)
draw.line((mapped('Rwrist'),(745,190)),fill='#cc4058',width=4)
draw.text((650,115),'柄上握點',font=face,fill='#a62d47')
draw.line((mapped('Lwrist'),(300,545)),fill='#1765bf',width=4)
draw.text((95,535),'空手位置',font=face,fill='#15529a')
draw.text((65,640),'依本輪原始投影點重畫的量測示意',font=small,fill='#365a50')
buffer=io.BytesIO()
diagram.convert('RGB').save(buffer,format='PNG')
target=BASE/'grip-proxy-diagram.png'
data=buffer.getvalue()
if target.exists() and target.read_bytes()!=data:
    raise SystemExit('Existing diagram differs; preserve and review before replacement')
if not target.exists():
    target.write_bytes(data)
print(json.dumps({'status':'EXACT_TECHNICAL_DIAGRAM_REBUILD','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'diagram_sha256':hashlib.sha256(data).hexdigest(),'image_calls':0}))
