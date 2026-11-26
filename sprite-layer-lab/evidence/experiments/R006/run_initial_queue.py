from pathlib import Path
import sys,json,subprocess
from datetime import datetime,timezone
root=Path(__file__).resolve().parent;project=root.parents[2]
for name in json.loads((root/'contracts/job-queue.json').read_text(encoding='utf-8'))['jobs']:
    folder=root/'attempts'/name
    if (folder/'execution.json').exists():raise SystemExit('Inspectpreviousrun:'+name)
    def log(status,**fields):
        with (root/'workflow-events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'timestamp_utc':datetime.now(timezone.utc).isoformat(),'step':'S02','job':name,'status':status,**fields},ensure_ascii=False)+'\n')
    log('STARTED');print('START '+name,flush=True);r=subprocess.run([sys.executable,str(project/'tools/invoke_luna.py'),str(folder)]);v=json.loads((folder/'execution.json').read_text(encoding='utf-8'));log('RAW_RETURNED' if v.get('raw_exists') else 'NO_IMAGE',execution=v)
    if r.returncode or not v.get('raw_exists'):raise SystemExit('Stopped; inspectcallfailure:'+name)
    print('RAW_RETURNED '+name,flush=True)
