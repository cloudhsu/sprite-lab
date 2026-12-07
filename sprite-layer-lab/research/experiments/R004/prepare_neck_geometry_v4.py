"""Keep V03; close the simplified mannequin's missing neck volume."""
from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent
source=root/'build_3d_guides_v03.py';code=source.read_text(encoding='utf-8')
for before,after in [('variants/V03','variants/V04'),('R004-G3D-V03','R004-G3D-V04'),('rig-v3.json','rig-v4.json'),("6:'L_SHOULDER_ARMOR',11:","6:'L_SHOULDER_ARMOR',7:'NECK',11:")]:
    assert before in code,before
    code=code.replace(before,after)
needle="    sphere(3,j['head'],[.15,.17,.17],[224,225,233]);"
assert needle in code
code=code.replace(needle,"    cylinder(7,j['chest']+[0,0,.025],j['head']+[0,0,-.13],.047,[216,177,145])\n"+needle)
target=root/'build_3d_guides_v04.py'
with target.open('x',encoding='utf-8',newline='\n') as f:f.write(code)
with (root/'contracts/neck-volume-v4.json').open('x',encoding='utf-8') as f:json.dump({'base_renderer':source.name,'base_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'renderer':target.name,'renderer_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'change':'Add the omitted neck cylinder to the simplified solid mannequin BODY. Existing joint positions, poses, bone/blade lengths and timing unchanged.','reason':'Root3D model inspection found head/torso joint data existed but intervening neck volume was not rendered.','origin':'project3D geometry correction, noAI generation','owner_acceptance':'PENDING'},f,indent=2)
