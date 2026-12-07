"""Root-only capture of this single failed tool event, never a chat transcript."""
from pathlib import Path
import hashlib,json
from datetime import datetime,timezone

root=Path(__file__).resolve().parents[4]
app=root/'sprite-pose-lab'
job=app/'evidence/experiments/R026/attempts/POSE-R026-HURT-E-A01'
cid='call_1f99b776323b4284b3f6fb475805953b'
log=next((Path.home()/'.codex/sessions').glob('**/*01a1ec7e-b958-7c41-a61c-63f19eba1669*'))
selected={}
for line in log.open(encoding='utf-8'):
    if not line.endswith('\n'):break
    row=json.loads(line);v=row.get('payload',{})
    if v.get('call_id')==cid:selected[v['type']]=v
call=selected['custom_tool_call'];out=selected['custom_tool_call_output']
assert 'tools.exec_command('in call['input']and'tools.image_gen__imagegen('in call['input']
assert 'CreateProcessAsUserW failed: 5'in json.dumps(out,ensure_ascii=False)
def put(path,value):
    with path.open('x',encoding='utf-8',newline='\n')as f:f.write(value if isinstance(value,str)else json.dumps(value,ensure_ascii=False,indent=2)+'\n')
put(job/'preimage-wrapper-A01.js',call['input'])
put(job/'preimage-wrapper-result-A01.json',out)
put(job/'preimage-classification-A01.json',{
    'status':'AWAITING_ORIGINAL_ASTRA_CLASSIFICATION','call_id':cid,'image_calls':0,
    'input_sha256':hashlib.sha256(call['input'].encode()).hexdigest(),
    'output_sha256':hashlib.sha256(json.dumps(out,ensure_ascii=False,sort_keys=True).encode()).hexdigest(),
    'basis':'exec_command threw before packet load; awaited rejection unwound wrapper before image tool. No returned image artifact or raw. Original claim retained, no resend.',
    'recorded_at_utc':datetime.now(timezone.utc).isoformat()})
print(json.dumps({'saved_tool_events':2,'image_calls':0,'claim_preserved':True}))
