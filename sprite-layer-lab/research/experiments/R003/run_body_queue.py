from pathlib import Path
import json,subprocess,sys
root=Path(__file__).resolve().parent;project=root.parents[2]
queue=json.loads((root/'contracts/body-job-queue.json').read_text(encoding='utf-8'))
for name in queue['jobs']:
    job=root/'attempts'/name
    if (job/'execution.json').exists():raise SystemExit('Inspect existing execution before retry: '+name)
    print('START '+name,flush=True)
    result=subprocess.run([sys.executable,str(project/'tools/invoke_luna.py'),str(job)])
    if result.returncode:raise SystemExit('Invocation error: '+name)
    outcome=json.loads((job/'execution.json').read_text(encoding='utf-8'))
    if outcome.get('exit_code')!=0 or not outcome.get('raw_exists'):raise SystemExit('No exact-call raw image; queue stopped: '+name)
    print('RAW_RETURNED '+name,flush=True)
print('Four body-pose raws returned; independent pose/anatomy review required.',flush=True)
