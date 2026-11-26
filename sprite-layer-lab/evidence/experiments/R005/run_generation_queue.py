from pathlib import Path
import json,subprocess,sys
from datetime import datetime,timezone
root=Path(__file__).resolve().parent;project=root.parents[2]
def event(value):
    value={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'step':'S03',**value}
    with (root/'workflow-events.jsonl').open('a',encoding='utf-8',newline='\n') as f:f.write(json.dumps(value,ensure_ascii=False)+'\n')
for name in json.loads((root/'contracts/job-queue.json').read_text(encoding='utf-8'))['jobs']:
    job=root/'attempts'/name
    if (job/'execution.json').exists():raise SystemExit('Inspect prior execution before any retry:'+name)
    event({'job':name,'status':'STARTED','inputs':str(job/'inputs.json')});print('START '+name,flush=True)
    result=subprocess.run([sys.executable,str(project/'tools/invoke_luna.py'),str(job)])
    outcome=json.loads((job/'execution.json').read_text(encoding='utf-8'))
    event({'job':name,'status':'RAW_RETURNED' if outcome.get('raw_exists') else 'NO_IMAGE','execution':outcome})
    if result.returncode or outcome.get('exit_code')!=0 or not outcome.get('raw_exists'):raise SystemExit('Stopped;inspect tool failure:'+name)
    print('RAW_RETURNED '+name,flush=True)
event({'status':'ALL_INITIAL_RAWS_RETURNED_NOT_VISUALLY_ACCEPTED'})
