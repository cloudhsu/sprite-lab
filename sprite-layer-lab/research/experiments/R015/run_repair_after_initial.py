"""Schedule the single reviewed repair only after existing Luna queue returns."""
from pathlib import Path
from datetime import datetime,timezone
import json,subprocess,sys,time
r=Path(__file__).resolve().parent;p=r.parents[2]
jobs=json.loads((r/'contracts/queue-remaining.json').read_text())['jobs']
print('WAIT: same Luna still serves initial direction queue; repair not started.',flush=True)
while not all((r/f'attempts/{j}/execution.json').exists() for j in jobs):time.sleep(10)
time.sleep(2)
job=r/'attempts/R015-N-F05-BODY-REPAIR-A02';assert not (job/'request.json').exists()
print('START reviewed N/F05 repair after initial queue.',flush=True)
result=subprocess.run([sys.executable,'-X','utf8',str(p/'tools/run_luna_queue.py'),str(r/'contracts/queue-N-repair.json')],cwd=p)
raise SystemExit(result.returncode)
