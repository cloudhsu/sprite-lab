from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent
source=root/'build_3d_guides_v02.py';code=source.read_text(encoding='utf-8')
for before,after in [("variants/V02","variants/V03"),("R004-G3D-V02","R004-G3D-V03"),("rig-v2.json","rig-v3.json"),("rw=[.08,.40,1.03]","rw=[.08,.45,1.03]"),("rw=[.20,.40,1.13]","rw=[.20,.45,1.13]"),("blade=[.45,.60,-.66]","blade=[.15,.80,-.58]")]:
    assert before in code,before
    code=code.replace(before,after)
target=root/'build_3d_guides_v03.py'
with target.open('x',encoding='utf-8',newline='\n') as f:f.write(code)
with (root/'contracts/resting-guard-v3.json').open('x',encoding='utf-8') as f:json.dump({'source_renderer':source.name,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'renderer':target.name,'renderer_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'reason':'V02 rest blade nearly follows NW camera axis; true foreshortening still makes it short/hidden. Increase shared3D anatomical-right low-guard component, not pixel blade length.','delta':'F01/F08 wrist lateral0.45, normalized blade axis[.15,.80,-.58]; F07 matches guard orientation. All other frame poses preserved fromV02.','fixed':'3D bone/blade lengths,8phase themes,timings,eight yaws,pitch and global batch-framing policy. Auto-fit scale/origin may differ between variants; each variant uses one fixed scale/origin for all64 frames.','acceptance':'PENDING'},f,indent=2)
