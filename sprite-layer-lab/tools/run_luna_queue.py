"""Resume the same Luna serially for a retained project queue, no hidden retries."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from datetime import datetime,timezone
import json,subprocess,sys
project=relocate(Path(__file__)).resolve().parents[1]
queue=relocate(Path(sys.argv[1])).resolve();lab_relative(queue, relocate(project/'evidence/experiments'))
root=queue.parent.parent
for name in json.loads(queue.read_text(encoding='utf-8'))['jobs']:
    folder=root/'attempts'/name
    if (folder/'execution.json').exists():raise SystemExit('Already executed; inspect '+name)
    def log(status,**details):
        with (root/'workflow-events.jsonl').open('a',encoding='utf-8') as f:
            f.write(json.dumps({'timestamp_utc':datetime.now(timezone.utc).isoformat(),'step':'S05',
                                'job':name,'status':status,**details},ensure_ascii=False)+'\n')
    log('STARTED');print('START '+name,flush=True)
    result=subprocess.run([sys.executable,str(project/'tools/invoke_luna.py'),str(folder)])
    if (folder/'control-hold.json').exists() and not (folder/'execution.json').exists():
        log('HELD_BEFORE_TOOL_CALL',control_hold=str(folder/'control-hold.json'),call_attempted=False)
        print('HELD '+name+'; no image call made.',flush=True)
        break
    execution=json.loads((folder/'execution.json').read_text(encoding='utf-8'))
    log('RAW_RETURNED' if execution.get('raw_exists') else 'NO_IMAGE',execution=execution)
    if result.returncode or not execution.get('raw_exists'):raise SystemExit('Stopped; inspect '+name)
    print('RAW_RETURNED '+name,flush=True)
