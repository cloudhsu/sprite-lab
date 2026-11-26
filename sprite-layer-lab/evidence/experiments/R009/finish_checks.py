"""Capture the authoritative boundary-test result and actual contrast previews."""
from pathlib import Path
import subprocess,sys,json
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parent;p=r.parents[2];checks=r/'checks'
run=subprocess.run([sys.executable,'-X','utf8','-m','unittest','discover','-s',str(r),'-p','test_export_boundary.py','-v'],cwd=p,capture_output=True)
(checks/'export-boundary-unittest.txt').write_bytes(run.stdout+run.stderr)
assert run.returncode==0
font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',22)
# Preserve aspect in final contact: columns are native width430 scaled2 and height225 scaled2.
contact=Image.new('RGB',(1720,970),'white');d=ImageDraw.Draw(contact)
for row,version in enumerate(['R009-V001','R009-V002']):
 im=Image.open(r/'composites'/version/'NW-F05.png').convert('RGBA').crop((350,780,780,1005))
 for col,(label,color) in enumerate([('深底',(30,36,46,255)),('淺底',(242,239,225,255))]):
  bg=Image.new('RGBA',im.size,color);bg.alpha_composite(im)
  d.text((col*860+12,row*485+5),version+' / '+label+' / 2倍檢視',fill='black',font=font)
  contact.paste(bg.convert('RGB').resize((860,450),Image.Resampling.NEAREST),(col*860,row*485+35))
contact.save(checks/'actual-foot-dark-light.png')
(checks/'boundary-and-contrast.json').write_text(json.dumps({'unittest_exit_code':run.returncode,'tests':3,'contact':'actual-foot-dark-light.png','contact_role':'DIAGNOSTIC_ONLY','art_modified':False},indent=2)+'\n',encoding='utf-8')
print('3 boundary tests PASS; actual final boot contact generated on dark/light backgrounds.')
