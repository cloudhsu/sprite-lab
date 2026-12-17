"""Append v3 proof, retaining both blocked preflights and runners."""
from pathlib import Path
import hashlib,json,subprocess,sys,time
HERE=Path(__file__).resolve().parent;LAB=HERE.parents[2];ROOT=LAB.parent
def sha(path):
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        while chunk:=stream.read(4*1024*1024):digest.update(chunk)
    return digest.hexdigest()
def write(path,data):
    with path.open('x',encoding='utf-8',newline='\n') as stream:json.dump(data,stream,ensure_ascii=False,indent=2);stream.write('\n')
began=time.perf_counter();result=subprocess.run([sys.executable,'-X','utf8','-m','unittest','discover','-s','tests','-p','test_comfyui_trial_v3.py','-v'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
write(HERE/'checks/unit-trial-v3.json',{'exit_code':result.returncode,'wall_seconds':time.perf_counter()-began,'stdout':result.stdout,'stderr':result.stderr})
if result.returncode:raise ValueError('Standard unittest failed; no graph')
prior=json.loads((HERE/'preflight-v2.json').read_bytes());files=[ROOT/p for p in prior['sha256']]
files.extend([HERE/'preflight-v2.json',HERE/'astra-preflight-v2.json',HERE/'run_trial_v3.py',HERE/'prepare_preflight_v3.py',HERE/'checks/unit-trial-v3.json',ROOT/'tests/test_comfyui_trial_v3.py'])
for tag in ('A01','A02'):
    if any((HERE/'jobs'/tag/name).exists() for name in ('started.json','raw.png')):raise ValueError('Destination used')
write(HERE/'preflight-v3.json',{'id':'COMFY-R003-SDXS-CPU-PREFLIGHT-V3','status':'AWAITING_ORIGINAL_ASTRA','supersedes':'preflight-v2.json',
      'jobs':prior['jobs'],'planned_UUIDs':'planned-jobs-v2.json','budgets':prior['budgets'],'hold_scope':prior['hold_scope'],'destinations':prior['destinations'],
      'corrections':['Parse exact SHA-bound preflight bytes.','Started receipt and wire bytes use same precomputed request digest.',
                     'Saved artifacts, decoded PNGs and valid opaque512 canvases are separate; alpha gate.','Both targeted cleanup HTTP statuses checked; errors preserved.'],
      'sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in files},'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
print(json.dumps({'preflight_sha256':sha(HERE/'preflight-v3.json'),'bound_files':len(set(files)),'standard_unittest':7,'exit_code':result.returncode,'graph_submissions':0}))
