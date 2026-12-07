"""Run exact committed tools in an isolated ignored tree, no model calls."""
from pathlib import Path
import hashlib,io,json,platform,subprocess,sys,tarfile
import PIL,numpy
ROOT=Path(__file__).resolve().parents[3];BASE=Path(__file__).resolve().parent
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
out=ROOT/'sprite-pose-lab/runtime/production-20261204'/('commit-EVIDENCE001-A02-'+head);out.mkdir(exist_ok=False)
paths=['sprite-layer-lab/workflow-stages.json','sprite-layer-lab/action-catalog.json','tools','lab-registry.json','sprite-layer-lab/tools','sprite-pose-lab/tools','evidence/distillations/SL-D001/capture_batch.py','evidence/distillations/SL-D001/test_capture_batch.py']
data=subprocess.check_output(['git','archive','--format=tar',head,*paths],cwd=ROOT)
with tarfile.open(fileobj=io.BytesIO(data))as archive:
 for member in archive.getmembers():
  if not(member.isfile()or member.isdir())or not(out/member.name).resolve().is_relative_to(out.resolve()):raise ValueError('Unsafe archive')
 archive.extractall(out,filter='data')
rows=[]
for folder,count in [('sprite-pose-lab/tools',63),('sprite-layer-lab/tools',22),('tools',13),('evidence/distillations/SL-D001',4)]:
 args=[sys.executable,'-B','-X','utf8','-m','unittest','discover','-s',folder,'-p','test_*.py'];r=subprocess.run(args,cwd=out,capture_output=True,text=True,encoding='utf-8')
 rows.append({'folder':folder,'expected_tests':count,'exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
 if r.returncode or f'Ran {count} tests'not in r.stderr:raise ValueError('Committed tests failed: '+r.stderr)
result={'status':'PASS_EXACT_COMMIT_TOOLS','commit':head,'tests':102,'results':rows,'dependencies':{'python':platform.python_version(),'Pillow':PIL.__version__,'numpy':numpy.__version__},'image_calls':0,
 'limits':'Unit/mocked tool behavior only; real archive hash/replay/browser checks are separately retained.'}
with(BASE/'committed-tools-A02.json').open('x',encoding='utf-8')as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'status':result['status'],'commit':head,'tests':102}))
