"""Owner correction: natural hanging guard takes precedence over exposing blade."""
from pathlib import Path
import hashlib,json
from datetime import datetime,timezone
root=Path(__file__).resolve().parent
source=root/'build_3d_guides_v04.py';code=source.read_text(encoding='utf-8')
for before,after in [('variants/V04','variants/V05'),('R004-G3D-V04','R004-G3D-V05'),('rig-v4.json','rig-v5.json'),('rw=[.08,.45,1.03]','rw=[.08,.28,.90]'),('rw=[.20,.45,1.13]','rw=[.15,.28,1.02]'),('blade=[.15,.80,-.58]','blade=[0,0,-1]')]:
    assert before in code,before
    code=code.replace(before,after)
before="j[side+'elbow']=ik(j[side+'shoulder'],j[side+'wrist'],.31,.27,[.1,sign*1.0,.05])"
after="j[side+'elbow']=ik(j[side+'shoulder'],j[side+'wrist'],.31,.27,[-1,.35,.02] if side=='R' and i in (0,6,7) else [.1,sign*1.0,.05])"
assert code.count(before)==1;code=code.replace(before,after)
target=root/'build_3d_guides_v05.py'
with target.open('x',encoding='utf-8',newline='\n') as f:f.write(code)
with (root/'contracts/relaxed-guard-v5.json').open('x',encoding='utf-8') as f:json.dump({'source_renderer':source.name,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'renderer':target.name,'renderer_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'owner_feedback':{'id':'FB-034','quote':'動作看起來是對了,為何第一與第八的劍的角度感覺好像是對外面歪那種感覺?通常持劍下垂不會拿那麼歪'},'interpretation':'Positive feedback on motion; resting guard requires correction. PriorV03/V04 increased lateral blade component to expose it inNW, at the expense of natural hanging posture.','delta':'F01/F08 wrist[.08,.28,.90], blade[0,0,-1]; F07 wrist[.15,.28,1.02],same down axis; elbow pole for those rest/recovery poses[-1,.35,.02] instead of outward flare.','fixed':'All attacking phasesF02-F06,3D lengths,cameras,frame themes,timing,anatomical right-hand weapon attachment unchanged. F08 duplicatesF01.','visibility_policy':'Accept legitimate occlusion and foreshortening. Do not splay the weapon only to make the full blade visible.','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'owner_acceptance':'Rest correction pending review; motion has positive owner feedback.'},f,ensure_ascii=False,indent=2)
