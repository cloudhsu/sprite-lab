"""Observe the one serial Luna queue, compose each completed exact source once."""
from pathlib import Path
import json,subprocess,sys,time
r=Path(__file__).resolve().parent;p=r.parents[2]
for d in ['N','NE','E','NW']:
 job=r/f'attempts/R016-{d}-PAULDRON-A01'
 while not (job/'execution.json').exists():time.sleep(10)
 status=json.loads((job/'execution.json').read_text())
 if status.get('exit_code') or not status.get('raw_exists'):raise SystemExit('Inspect failed '+job.name)
 version=f'R016-{d}-V001'
 if (r/f'composites/{version}').exists():raise SystemExit('Inspect existing/partial '+version)
 for script,args in [('compose_caps.py',[d,'--version',version]),('publish.py',[d,version])]:
  result=subprocess.run([sys.executable,'-X','utf8',str(r/script),*args],cwd=p)
  if result.returncode:raise SystemExit(result.returncode)
 print('READY_FOR_IMAGE_REVIEW '+version,flush=True)
