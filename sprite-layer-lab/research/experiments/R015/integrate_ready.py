"""Round-only observer: integrate completed raw pairs, never starts image calls."""
from pathlib import Path
from datetime import datetime,timezone
import json,subprocess,sys,time,traceback
r=Path(__file__).resolve().parent;p=r.parents[2]
pending=list(sys.argv[1:]);assert pending and set(pending)<=set(['N','NE','E','S','SW','W'])
def run(*args):
 result=subprocess.run([sys.executable,'-X','utf8',*map(str,args)],cwd=p)
 if result.returncode:raise RuntimeError('Integration stopped: '+str(args))
completed=set();seen=set()
while pending:
 for d in list(pending):
  for role in ['BODY','RIGHT']:
   job=r/f'attempts/R015-{d}-{role}-A01';exe=job/'execution.json'
   if exe.is_file() and job.name not in seen:
    try:status=json.loads(exe.read_text())
    except json.JSONDecodeError:continue
    if not status.get('raw_exists'):raise SystemExit('NO_IMAGE: root must inspect '+str(job))
    run(r/'record_returns.py');run(p/'tools/build_stage_board.py');seen.add(job.name);print('RECEIPT '+job.name,flush=True)
  if not all((r/f'attempts/R015-{d}-{role}-A01/execution.json').exists() for role in ['BODY','RIGHT']):continue
  try:
   v1=f'R015-{d}-V001';v2=f'R015-{d}-V002'
   if not (r/f'composites/{v1}').exists():run(r/'compose_direction.py',d,'--version',v1,'--edge-repair','--surface-depth')
   if not (r/f'contracts/registration-{d}.json').exists():run(r/'derive_registration.py',d,'--source-version',v1)
   if not (r/f'composites/{v2}').exists():run(r/'compose_direction.py',d,'--version',v2,'--registered','--edge-repair','--surface-depth')
   with (r/'integration-events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'timestamp_utc':datetime.now(timezone.utc).isoformat(),'direction':d,'candidate':v2,'status':'WRITTEN_REQUIRES_VISUAL_REVIEW','image_calls_started_by_this_script':0})+'\n')
   print('CANDIDATE '+v2,flush=True);pending.remove(d);completed.add(d);run(p/'tools/build_stage_board.py')
  except Exception:
   dest=r/f'checks/integration-error-{d}.txt';dest.write_text(traceback.format_exc(),encoding='utf-8');raise
 if pending:time.sleep(15)
print('Integrated all requested pairs; visual/owner acceptance still separate.',flush=True)
