"""Bind current rejected artifacts to a failed required-evidence gate."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from datetime import datetime,timezone
import hashlib,json
root=relocate(Path(__file__)).resolve().parents[1];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
path=root/'viewer/catalog.json';before=path.read_bytes();catalog=json.loads(before)
records=[]
for v in catalog['versions']:
    if not v['id'].startswith(('R005-','R006-')):continue
    v['review_ready']=False;v['publication_purpose']='DIAGNOSTIC_OR_FAILURE_ARCHIVE'
    if v.get('owner_acceptance')=='REJECTED':
        for direction in v['directions'].values():direction['status']='OWNER_REJECTED'
    frames=v.get('directions',{}).get('NW',{}).get('frames',[])
    for frame in frames:
        selected=(v['id'] in ['R005-V003','R005-V004'] and frame['id']=='F05') or v['id'] in ['R006-A-V001','R006-B-V001']
        if not selected:continue
        image=relocate(root/'viewer'/frame['image']).resolve();lab_relative(image, root)
        records.append({'case_id':v['id']+'-NW-'+frame['id'],'image':lab_relative(image, root).as_posix(),
                        'image_sha256':sha(image),'owner_disposition':'REJECTED',
                        'checks':{
                            'both_visible_hand_sides':{'status':'REVIEW' if v['id']=='R005-V004' else 'FAIL'},
                            'palm_surface_thumb_and_finger_order':{'status':'REVIEW' if v['id']=='R005-V004' else 'FAIL'},
                            'whole_arm_rotation_reachability':{'status':'FAIL' if v['id'].startswith('R005') else 'NOT_ESTABLISHED'},
                            'source_lengths_and_occlusion':{'status':'REVIEW'},
                            'final_visible_geometry_and_edges':{'status':'REVIEW'}},
                        'note':'Historical image only. A new candidate must have a new image identity and all applicable evidence; prior UNKNOWN/LEFT_SUPPORTED wording is not PASS.'})
manifest={'version':1,'created_at_utc':datetime.now(timezone.utc).isoformat(),'cases':records,
          'required_evidence_contract':'evidence/experiments/R006/REVIEW_RECOVERY.md'}
manifest_path=root/'review-readiness.json'
with manifest_path.open('x',encoding='utf-8') as f:json.dump(manifest,f,ensure_ascii=False,indent=2);f.write('\n')
history=relocate(root/'evidence/experiments/R006/history/catalog'/('before-readiness-'+hashlib.sha256(before).hexdigest()+'.json'))
history.parent.mkdir(parents=True,exist_ok=True);history.write_bytes(before)
catalog['review_readiness']={'ready_count':0,'status':'BLOCKED',
 'message':'目前沒有通過基本手別與腕臂旋轉自檢的正式人物候選。以下版本保留作方法診斷與失敗追溯，不是待你驗收的成果。',
 'record':'../evidence/experiments/R006/REVIEW_RECOVERY.md'}
path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Readiness manifest created for '+str(len(records))+' rejected images; ready candidates=0.')
