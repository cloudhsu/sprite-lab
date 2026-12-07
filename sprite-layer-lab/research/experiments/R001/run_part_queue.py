"""Execute the four frozen R001 jobs sequentially in the same Luna session."""
from pathlib import Path
import subprocess, sys, json
root=Path(__file__).resolve().parent
jobs=['R001-BODY-A01','R001-NW-K01-ARM-A01','R001-NW-K02-ARM-A01','R001-NW-K03-ARM-A01']
for name in jobs:
    job=root/'attempts'/name
    if (job/'execution.json').exists():
        raise SystemExit('Existing execution; inspect before any retry: '+name)
    result=subprocess.run([sys.executable,str(root/'invoke_luna.py'),str(job)])
    if result.returncode:
        raise SystemExit('Invocation failed: '+name)
    record=json.loads((job/'execution.json').read_text(encoding='utf-8'))
    if record.get('exit_code') != 0 or not record.get('raw_exists'):
        raise SystemExit('Raw artifact missing or failed: '+name)
print('R001 four-job raw queue complete; visual acceptance remains pending.')
