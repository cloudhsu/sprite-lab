"""Capture the single authoritative recorder test pass and JS parse checks."""
from pathlib import Path
import subprocess,sys,json
r=Path(__file__).resolve().parent;p=r.parents[2];base=r/'checks';base.mkdir(exist_ok=True)
number=1
while (base/f'code-A{number:02}').exists():number+=1
out=base/f'code-A{number:02}';out.mkdir()
run=subprocess.run([sys.executable,'-X','utf8','-m','unittest','discover','-s','tools','-p','test_workflow_recording.py','-v'],cwd=p,capture_output=True)
(out/'recorder-unittest.txt').write_bytes(run.stdout+run.stderr)
print((run.stdout+run.stderr).decode('utf-8',errors='replace'))
assert run.returncode==0
js=[]
for name in ['viewer/app.js','viewer/report.js','viewer/progress.js','viewer/motion-reference.js']:
 result=subprocess.run(['node','--check',name],cwd=p,capture_output=True)
 js.append({'path':name,'exit_code':result.returncode,'stderr':result.stderr.decode('utf-8')});assert result.returncode==0
(out/'code-checks.json').write_text(json.dumps({'unittest_exit_code':0,'unittest_output':'recorder-unittest.txt','JS_parse_checks':js},indent=2)+'\n',encoding='utf-8')
