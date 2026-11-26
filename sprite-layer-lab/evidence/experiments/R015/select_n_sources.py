from pathlib import Path
import json,hashlib,sys
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();packet=json.loads((r/'contracts/adopted-source-overrides-N-body-v1.json').read_text());packet['sources']['BODY']['F05']['raw']='evidence/experiments/R015/attempts/R015-N-F05-BODY-REPAIR-A02/raw.png';packet['sources']['RIGHT']={}
for key in sys.argv[1:]:
 assert key in [f'F{i:02}' for i in range(1,8)];file=r/f'derived/N-RIGHT-repair-A02/{key}-complete512.png'
 if key=='F06':file=r/'derived/N-RIGHT-repair-A02/fragment-clean-F06/RIGHT-complete512.png'
 packet['sources']['RIGHT'][key]={'path':file.relative_to(p).as_posix(),'sha256':sha(file),'raw':'evidence/experiments/R015/attempts/R015-N-RIGHT-REPAIR-A02/raw.png','reason':'Actual repair source comparison: blade-tip residual improves;full source joint/grip visually reviewed separately;hand side UNKNOWN;F06detachedpurplefragmentindependentlymasked'}
packet['acceptance']='TRIAL_SELECTION_NOT_OWNER_APPROVAL';dest=r/'contracts/adopted-source-overrides-N-v2.json';assert not dest.exists();dest.write_text(json.dumps(packet,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Selected N BODYF05 plus RIGHT '+','.join(sys.argv[1:]))
