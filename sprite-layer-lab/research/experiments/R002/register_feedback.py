from pathlib import Path
import json,hashlib
from datetime import datetime,timezone
project=Path(__file__).resolve().parents[3]
catalog_path=project/'viewer/catalog.json';catalog=json.loads(catalog_path.read_text(encoding='utf-8'))
for version in catalog['versions']:
    if version['id'].startswith('R001-'):
        version['status']='OWNER_REJECTED'
        version['note']='使用者已指出持劍手手指方向錯誤、臂長不足，以及 K02/K03 在背側揮劍；保留失敗對照。'
        version['directions']['NW']['status']='OWNER_REJECTED';version['directions']['NW']['note']=version['note']
        version['reference']['note']='僅作角色材料參考；其中持劍手不作正確右手的解剖依據。'
        for frame in version['directions']['NW']['frames']:
            frame['verdict']='使用者已否定持劍來源';frame['note']='持劍來源的手形與完整尺度未通過；K02、K03 同時有胸背深度問題。'
            for layer in frame['layers']:
                if layer['id']=='ARM_R_WEAPON':layer['label']='持劍臂原圖（手形未通過）'
            frame['sources'].append({'label':'使用者回饋及撤回的舊判斷','path':'../evidence/experiments/R002/feedback.json'})
catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
evolution=project/'evolution.jsonl';events=[json.loads(row) for row in evolution.read_text(encoding='utf-8').splitlines() if row.strip()]
assert not any(event['event_id']=='EV-014' for event in events)
event={'event_id':'EV-014','type':'OWNER_REJECTION_AND_REVIEW_CORRECTION','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'origin_kind':'PROJECT_SOURCE','origin_basis':'DOCUMENTED','source_ref':'evidence/experiments/R002/feedback.json','previous_round':'R001','new_round':'R002','before_method_version':'0.5','after_method_version':'0.6','change':'Independently verify thumb/fingers/palm anatomy and full arm/sword scale before body occlusion. Adopt owner NW/SE direction-specific layer order; withdraw previous no-left-hand finding.','affected_disposition':'REJECTED','historical_bytes':'R001 original artifacts and C001 remain unchanged; current catalog overlays the owner disposition.'}
with evolution.open('a',encoding='utf-8',newline='\n') as stream:stream.write(json.dumps(event,ensure_ascii=False)+'\n')
old=project/'evidence/experiments/R001';inventory=json.loads((old/'checkpoints/C001/inventory.json').read_text(encoding='utf-8'))
for row in inventory['artifacts']:assert hashlib.sha256((old/row['path']).read_bytes()).hexdigest()==row['sha256']
print('Owner correction recorded; previous checkpoint bytes unchanged.')
