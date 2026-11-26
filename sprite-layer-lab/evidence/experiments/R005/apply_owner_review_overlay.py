"""Current viewer disposition overlays never rewrite historical source reviews."""
from pathlib import Path
import hashlib, json
from datetime import datetime, timezone

root = Path(__file__).resolve().parent
project = root.parents[2]
catalog_path = project/'viewer/catalog.json'
before = catalog_path.read_bytes()
snapshot = root/'history/catalog'/('before-owner-free-hand-'+hashlib.sha256(before).hexdigest()+'.json')
snapshot.parent.mkdir(parents=True, exist_ok=True)
if not snapshot.exists(): snapshot.write_bytes(before)
catalog = json.loads(before)
affected = []
for version in catalog['versions']:
    if version['id'] not in ['R005-V001','R005-V002','R005-V003']: continue
    direction = version['directions']['NW']
    direction['note'] = 'F05使用者否決：空手應為左手、腕部彎曲不自然；三版共用同一BODY來源。F03另有服裝/武器問題；皆未驗收。'
    for frame in direction['frames']:
        if frame['id'] != 'F05': continue
        frame['verdict'] = '使用者否決／空左手與腕姿'
        frame['note'] = '使用者肯定持劍右手；否決空手手別及腕臂自然性。正在另存局部修正版，原始圖與歷史量測均保留。'
        frame['owner_review'] = {'id':'OWNER-F05-FREE-HAND-001', 'status':'REJECTED',
                                 'issues':['FREE_LEFT_HAND_CHIRALITY','FREE_LEFT_ARM_WRIST_ERGONOMICS'],
                                 'unique_human_reviewed_image': version['id']=='R005-V003'}
        record = {'label':'使用者本格否決與漏檢紀錄','path':'../evidence/experiments/R005/reviews/OWNER-F05-FREE-HAND-001.md'}
        if record not in frame['sources']: frame['sources'].append(record)
        affected.append(version['id'])
catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
out = root/'checks/owner-review-overlay.json'
value = {'recorded_at_utc':datetime.now(timezone.utc).isoformat(), 'record':'reviews/OWNER-F05-FREE-HAND-001.md',
         'affected_versions':affected, 'human_reviewed_unique_images':1, 'new_human_issue_count':2,
         'prior_automatic_hand_ergonomics_detection':False, 'historical_raw_and_review_unchanged':True}
if not out.exists(): out.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(value,ensure_ascii=False))
