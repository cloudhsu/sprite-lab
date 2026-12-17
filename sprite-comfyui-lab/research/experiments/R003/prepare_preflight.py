"""Bind the actual downloaded files, environment, workflows and bounded runner."""
from pathlib import Path
import hashlib
import json
import subprocess

HERE=Path(__file__).resolve().parent
LAB=HERE.parents[2]
ROOT=LAB.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,data):
    with p.open('x',encoding='utf-8',newline='\n') as stream:json.dump(data,stream,ensure_ascii=False,indent=2);stream.write('\n')
download=json.loads((HERE/'model-download-A02.json').read_bytes())
bridge=json.loads((HERE/'taesd-bridge.json').read_bytes())
if download['status']!='VERIFIED' or not bridge['original_tensor_dtype_and_values_preserved']:
    raise ValueError('Source/bridge not verified')
models=[LAB/x['path'] for x in download['files']]+[LAB/bridge['target']]
env=json.loads((HERE/'environment.json').read_bytes())
schema=json.loads((HERE/'environment-object_info.json').read_bytes())
checks=[]
for tag in ('A01','A02'):
    graph=json.loads((HERE/'jobs'/tag/'api-prompt.json').read_bytes())
    for node in graph.values():
        spec=schema[node['class_type']]
        required=spec['input']['required']
        for name,kind in required.items():
            value=node['inputs'][name]
            if isinstance(kind[0],list) and value not in kind[0]:raise ValueError('Value outside actual schema enum')
    if (HERE/'jobs'/tag/'raw.png').exists() or (HERE/'jobs'/tag/'started.json').exists():raise ValueError('Destination already used')
    checks.append({'job':tag,'node_classes_and_enums_match_actual_schema':True,'fresh_raw_destination':True})
if env['git_commit']!='81ede5430d11d1b4020e8bf0d84fbf990896696e' or env['source_dirty'] or env['backend']!='CPU':
    raise ValueError('Unexpected source/environment')
write(HERE/'schema-check.json',{'jobs':checks,'scope':'Node class/required enum checks only. Server performs full graph validation on reviewed submission.'})
files=[ROOT/'AGENTS.md',ROOT/'LAB_GOVERNANCE.md',ROOT/'lab-registry.json',LAB/'AGENTS.md',
       ROOT/'sprite-layer-lab/runtime/generation-hold.json',*models]
files.extend(p for p in HERE.rglob('*') if p.is_file() and p.name!='preflight.json' and '__pycache__' not in p.parts)
comfy=LAB/'runtime/ComfyUI'
files.extend(comfy/p for p in ('comfy/model_detection.py','comfy/supported_models.py','comfy/taesd/taesd.py','comfy/latent_formats.py','nodes.py'))
files.append(LAB/'tools/snapshot_environment.py')
write(HERE/'preflight.json',{'id':'COMFY-R003-SDXS-CPU-PREFLIGHT','status':'AWAITING_ORIGINAL_ASTRA',
    'git_HEAD':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
    'jobs':['COMFY-R003-A01','COMFY-R003-A02'],'budgets':json.loads((HERE/'contract.json').read_bytes())['budgets'],
    'hold_scope':'Original Luna hold remains byte-identical. This preflight requests only the two local Comfy jobs; no builtin/API fallback or global release.',
    'destinations':[f'sprite-comfyui-lab/research/experiments/R003/jobs/{tag}/raw.png' for tag in ('A01','A02')],
    'sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in files},'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
print(json.dumps({'preflight_sha256':sha(HERE/'preflight.json'),'bound_files':len(set(files)),'jobs':2,'new_model_calls':0}))
