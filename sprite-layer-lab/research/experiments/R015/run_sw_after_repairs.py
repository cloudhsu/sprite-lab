from pathlib import Path
import subprocess,sys,time,json
r=Path(__file__).resolve().parent;p=r.parents[2]
print('WAIT for same Luna to complete N BODY,N RIGHT,S local patch.',flush=True)
while not (r/'attempts/R015-S-F03-SHOULDER-REPAIR-A02/execution.json').exists():time.sleep(10)
time.sleep(2)
result=subprocess.run([sys.executable,'-X','utf8',str(p/'tools/run_luna_queue.py'),str(r/'contracts/queue-SW-repair.json')],cwd=p);raise SystemExit(result.returncode)
