"""Test exact committed Python tools in an isolated ignored tree, not this checkout."""
from pathlib import Path
from datetime import datetime,timezone
import io,json,subprocess,sys,tarfile
import numpy,PIL
ROOT=Path(__file__).resolve().parents[4]
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
out=ROOT/'sprite-pose-lab/runtime/production-20261204'/('commit-tools-MOTION004-'+commit)
out.mkdir(exist_ok=False)
paths=['sprite-pose-lab/tools','evidence/distillations/SL-D001/capture_batch.py','evidence/distillations/SL-D001/test_capture_batch.py']
b=subprocess.check_output(['git','archive','--format=tar',commit,*paths],cwd=ROOT)
with tarfile.open(fileobj=io.BytesIO(b))as archive:
    for m in archive.getmembers():
        if not(m.isfile()or m.isdir())or not(out/m.name).resolve().is_relative_to(out.resolve()):raise ValueError('Unsafe archive member')
    archive.extractall(out,filter='data')
results=[]
for folder,pattern,count in [('sprite-pose-lab/tools','test*.py',60),('evidence/distillations/SL-D001','test_capture_batch.py',4)]:
    args=[sys.executable,'-X','utf8','-m','unittest','discover','-s',folder,'-p',pattern]
    r=subprocess.run(args,cwd=out,capture_output=True,text=True,encoding='utf-8')
    results.append({'command':args[1:],'cwd':'ISOLATED_COMMIT_TREE','exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
    if r.returncode or f'Ran {count} tests'not in r.stderr:raise ValueError('Committed tool tests failed: '+r.stderr)
record={'status':'PASS_EXACT_COMMIT_TOOLS','commit':commit,'recorded_at_utc':datetime.now(timezone.utc).isoformat(),
        'archive_paths':paths,'external_dependencies':{'python':sys.version,'numpy':numpy.__version__,'Pillow':PIL.__version__},
        'results':results,'image_model_calls':0,'limits':'Unit/mocked tools only; no new art or Skill behavior evaluation. Browser checks separately bind same submitted UI bytes.'}
p=Path(__file__).with_name('committed-tools-A01.json')
with p.open('x',encoding='utf-8')as f:json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'status':record['status'],'commit':commit,'unit_tests':64}))
