from pathlib import Path
import sys,json,subprocess
from datetime import datetime,timezone
root=Path(__file__).resolve().parent;project=root.parents[2]
for name in json.loads((root/'contracts/followup-job-queue.json').read_text(encoding='utf-8'))['jobs']:
    folder=root/'attempts'/name
    if (folder/'execution.json').exists():raise SystemExit('Inspect existing execution:'+name)
    def log(status,**kwargs):
        with (root/'workflow-events.jsonl').open('a',encoding='utf-8',newline='\n') as f:f.write(json.dumps({'timestamp_utc':datetime.now(timezone.utc).isoformat(),'step':'DOC' if '-DOC-' in name else 'S03','job':name,'status':status,**kwargs},ensure_ascii=False)+'\n')
    log('STARTED');print('START '+name,flush=True)
    r=subprocess.run([sys.executable,str(project/'tools/invoke_luna.py'),str(folder)])
    execution=json.loads((folder/'execution.json').read_text(encoding='utf-8'));log('RAW_RETURNED' if execution.get('raw_exists') else 'NO_IMAGE',execution=execution)
    if r.returncode or not execution.get('raw_exists'):raise SystemExit('Stopped;inspect failure:'+name)
    print('RAW_RETURNED '+name,flush=True)
