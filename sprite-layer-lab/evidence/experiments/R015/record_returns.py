"""Integrate actual per-call receipts; timestamps remain original in execution."""
from pathlib import Path
import json,sys
r=Path(__file__).resolve().parent;sys.path.insert(0,str(r));from compose_direction import stage
for job in sorted((r/'attempts').iterdir()):
 if not (job/'execution.json').exists() or not (job/'raw.png').exists():continue
 inp=json.loads((job/'inputs.json').read_text());d=inp['direction'];role=inp['role']
 for key in inp['frames']:stage(d,key,'generate',[job/'raw.png',job/'execution.json',job/'inputs.json'],'實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。',tag='RAW-'+role)
print('Integrated all completed raw receipts; no pending calls counted.')
