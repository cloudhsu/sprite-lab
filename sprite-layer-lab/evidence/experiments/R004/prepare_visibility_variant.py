"""Preserve V01; change shared3D choreography, never per-view pixel positions."""
from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent
source=root/'build_3d_guides.py';code=source.read_text(encoding='utf-8')
replacements={
"root=Path(__file__).resolve().parent;project=root.parents[2]":"round_root=Path(__file__).resolve().parent;project=round_root.parents[2];root=round_root/'variants/V02';root.mkdir(parents=True,exist_ok=False)",
"rw=[.08,.29,1.03],lw=[.04,-.33,1.00],blade=[.65,0,-.76]":"rw=[.08,.40,1.03],lw=[.04,-.33,1.00],blade=[.45,.60,-.66]",
"rw=[.95,.12,1.40]":"rw=[1.02,.04,1.37]",
"rw=[.20,.28,1.13],lw=[0,-.34,1.02],blade=[.55,0,-.83]":"rw=[.20,.40,1.13],lw=[0,-.34,1.02],blade=[.45,.60,-.66]",
"R004-G3D-V01":"R004-G3D-V02",
"rig-v1.json":"rig-v2.json"
}
for before,after in replacements.items():
    assert code.count(before)>=1,before
    code=code.replace(before,after)
target=root/'build_3d_guides_v02.py'
with target.open('x',encoding='utf-8',newline='\n') as f:f.write(code)
with (root/'contracts/visibility-variant-v2.json').open('x',encoding='utf-8') as f:json.dump({'base_renderer':source.name,'base_renderer_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'new_renderer':target.name,'new_renderer_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'changes':['F01/F08 right wrist slightly lateral and resting blade has anatomical-right component; F07 follows the same rest orientation.','F05 wrist slightly farther forward and toward midline to separate grip from NW head silhouette.'],'fixed':['Same3D bone and blade lengths','Same8 camera views, pitch, scale/root policy','Same phase semantics/timing','F08 exactF01 geometry','No per-view pose edits or mirrored hands'],'source':'Existing Astra read-only R004 V01 visual review','status':'TRIAL_PENDING_VISUAL_REVIEW'},f,indent=2)
print(target)
