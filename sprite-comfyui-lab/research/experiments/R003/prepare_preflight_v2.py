"""Supersede BLOCKED v1 without rewriting it or its bound runner."""
from pathlib import Path
import hashlib,json,subprocess,sys,time,uuid

HERE=Path(__file__).resolve().parent;LAB=HERE.parents[2];ROOT=LAB.parent
def sha(path):
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        while chunk:=stream.read(4*1024*1024):digest.update(chunk)
    return digest.hexdigest()
def write(path,data):
    with path.open('x',encoding='utf-8',newline='\n') as stream:json.dump(data,stream,ensure_ascii=False,indent=2);stream.write('\n')
checks=HERE/'checks';checks.mkdir(exist_ok=True)
began=time.perf_counter()
test=subprocess.run([sys.executable,'-X','utf8','-m','unittest','discover','-s','tests','-p','test_comfyui_trial.py','-v'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
write(checks/'unit-trial-v2.json',{'argv':'venv python -X utf8 -m unittest discover -s tests -p test_comfyui_trial.py -v','exit_code':test.returncode,
                               'wall_seconds':time.perf_counter()-began,'stdout':test.stdout,'stderr':test.stderr})
if test.returncode:raise RuntimeError('Unit checks failed; preserve receipt, no graph')
write(checks/'initial-unit-temp-failure.json',{'stage':'Earlier managed-sandbox unittest invocation','passed':2,'errors':2,'total':4,
    'cause_observed':'PermissionError while writing/cleaning Windows OS Temp fixtures; no graph submitted.',
    'resolution':'Use verified workspace runtime TemporaryDirectory and rerun standard unittest with the authorized process permissions.',
    'image_model_calls':0})
write(HERE/'planned-jobs-v2.json',{tag:str(uuid.uuid4()) for tag in ('A01','A02')})
write(checks/'preflight-amendment-v2.json',{'prior':'../preflight.json','prior_review':'../astra-preflight.json','prior_state':'BLOCKED',
    'prior_submissions':0,'corrections':['Persist job UUID before POST; response identity and targeted interrupt.',
        'Parse and submit the same hash-verified API/UI bytes from memory.','Validate complete PNG/mode/size/exact bytes and prompt-scoped uncached sampler event.',
        'Count actual POST, acknowledgements, saved bytes and decoded images separately; RSS precheck; retain cleanup errors.'],
    'old_contract_and_runner_retained':True,'new_runner':'../run_trial_v2.py'})
previous=json.loads((HERE/'preflight.json').read_bytes())
files=[ROOT/p for p in previous['sha256']]
files.extend([HERE/'run_trial_v2.py',HERE/'prepare_preflight_v2.py',HERE/'planned-jobs-v2.json',HERE/'astra-preflight.json',HERE/'preflight.json',
              ROOT/'tests/test_comfyui_trial.py',LAB/'runtime/ComfyUI/server.py',*checks.glob('*.json')])
for tag in ('A01','A02'):
    if any((HERE/'jobs'/tag/x).exists() for x in ('started.json','raw.png')):raise ValueError('Destination already used')
write(HERE/'preflight-v2.json',{'id':'COMFY-R003-SDXS-CPU-PREFLIGHT-V2','status':'AWAITING_ORIGINAL_ASTRA','supersedes':'preflight.json',
    'jobs':['COMFY-R003-A01','COMFY-R003-A02'],'planned_UUIDs':'planned-jobs-v2.json','budgets':previous['budgets'],'hold_scope':previous['hold_scope'],
    'destinations':previous['destinations'],'sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in files},
    'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
print(json.dumps({'preflight_sha256':sha(HERE/'preflight-v2.json'),'bound_files':len(set(files)),'tests_exit_code':test.returncode,'graph_submissions':0}))
