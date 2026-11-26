"""Inventory actual guide coverage; create a plan worklist, never synthetic art."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
from PIL import Image
r=Path(__file__).resolve().parent;p=r.parents[2]
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
def put(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('x',encoding='utf-8') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
def utc():return datetime.now(timezone.utc).isoformat()
def source_record(path):
 return {'path':path.relative_to(p).as_posix(),'sha256':sha(path),'bytes':path.stat().st_size}
timeline=json.loads((p/'action-timeline.json').read_text(encoding='utf-8'))
catalog=json.loads((p/'action-catalog.json').read_text(encoding='utf-8'))
v=json.loads((p/'evidence/experiments/R004/variants/V05/catalog-entry.json').read_text(encoding='utf-8'))
assert len(timeline['frames'])==8 and len(v['directions'])==8
cases=[]
for direction,content in v['directions'].items():
 assert [f['id'] for f in content['frames']]==[f['id'] for f in timeline['frames']]
 for f in content['frames']:
  paths=[p/f[key].removeprefix('../') for key in ['image','composition_record']]
  mesh=next(s for s in f['sources'] if s['path'].endswith('-mesh.json'))
  paths.append(p/mesh['path'].removeprefix('../'))
  assert all(path.is_file() for path in paths),(direction,f['id'])
  detailed=direction=='NW' and f['id']=='F05'
  row={'action':'atk01','direction':direction,'frame':f['id'],'phase':f['phase'],'duration_ms':next(x['duration_ms'] for x in timeline['frames'] if x['id']==f['id']),
       'geometry_sources':[source_record(path) for path in paths],'guide_size':list(Image.open(paths[0]).size),
       'general_geometry_files':'PRESENT_NOT_ANATOMY_ACCEPTANCE','detailed_left_arm_review': 'R008_NW_F05_ONLY' if detailed else 'NOT_YET_REVIEWED',
       'full_right_grip_blade_axis':'NEEDS_PER_PHASE_REVIEW','foot_shape_projection':'NEEDS_PER_PHASE_REVIEW',
       'production_layers':'NOT_PREPARED_THIS_ROUND','generation_inputs':'NOT_READY','new_art_calls':0,'approved_final':False}
  if detailed:row['detailed_left_sources']=[source_record(p/'evidence/experiments/R008/guide-variants/V02/model/F05-left-hand-rig.json'),source_record(p/'evidence/experiments/R008/guide-variants/V02/guides/LEFT-hand-NW-detail.png')]
  cases.append(row)
assert len(cases)==64
result={'id':'R010-READINESS-v1','created_at_utc':utc(),'scope':'Actual-file coverage, not anatomical/artistic approval. The existing detailed left-hand evidence has only been reviewed for NW/F05.',
        'catalog':source_record(p/'action-catalog.json'),'timeline':source_record(p/'action-timeline.json'),'logical_atk01_cells':64,
        'general_geometry_present':len(cases),'reviewed_detailed_left_hand_cases':sum(c['detailed_left_arm_review']=='R008_NW_F05_ONLY' for c in cases),
        'complete_generation_ready_cells':0,'new_image_calls':0,'approved_directional_clips':0,'cases':cases}
put(r/'checks/readiness-v1.json',result)
lines=['# R010準備度：有底稿，不等於已有完成人物','', '文件ID：DOC-R010-READINESS｜版本：1｜日期：2026-11-19｜狀態：實際檔案盤點完成，生成準備尚未完成','',
       '已逐項回讀atk01八方向八相位的幾何色塊、合成配方與mesh檔案，64/64組都存在，尺寸及hash在[原始盤點](checks/readiness-v1.json)。這是檔案涵蓋度，不是64格解剖、造型或人物產圖通過。','',
       '細化空左臂／掌指的既有像素審查只有NW/F05。RIGHT完整握持／刃柄軸、足部造型／投影與每格疊序仍須逐相位審查。本輪未準備新的生成輸入，也沒有新圖。','',
       '| NW格 | 主題 | 既有一般3D檔案 | 細化空左臂證據 | 本輪新人物圖 |','| --- | --- | --- | --- | --- |']
for c in cases:
 if c['direction']=='NW':lines.append(f"| {c['frame']} | {c['phase']} | 有 | {'僅此格有R008審查，其他必要項仍待補' if c['detailed_left_arm_review']=='R008_NW_F05_ONLY' else '待準備／審查'} | 未生成 |")
lines+=['','## 各方向狀態','','| 方向 | 一般幾何相位 | 正式完成方向動畫 |','| --- | --- | --- |']
for d in catalog['direction_production_order']:lines.append(f'| {d} | 8/8檔案存在 | 0 |')
lines+=['','## 尚未完成的前置工作','',
        '- R009靴型兩次修補仍投影FAIL：先準備可辨鞋楦與足向的導引，不再只靠方塊或數字點圖。','- 既有RIGHT刃柄軸REVIEW：核對完整劍與握持，不因遮擋縮短／換手；原BODY後見校準與布局FAIL如實保留。','- 逐相位補肩肘腕／掌面／指序／足底及深度，並檢最終alpha接縫與全段範圍。','- 固定idle接點，以及atk01單段回待機與未來連段分支的資料角色；精確接點待姿勢連播後凍結。','',
        'move、dash、cast、hurt、atk02／03目前是規劃條目，沒有因共用角色便自動獲得上述幾何資料或完整圖層。','',
        '[整體安排](../../../ACTION_PRODUCTION_PLAN.md) · [當前相位權威](../../../action-timeline.json)']
(r/'READINESS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
events=[
 {'step_id':'R010/S01','status':'DONE','operation':'Retain owner feedback and register 8 action IDs, aliases, scope and order.','inputs':['evidence/decisions/FB-052-054-action-planning.md'],'outputs':['action-catalog.json'],'new_image_calls':0},
 {'step_id':'R010/S02','status':'DONE','operation':'Read/hash existing atk01 color guides, recipes and meshes across all directions/phases; separate reviewed detailed hand coverage.','outputs':['evidence/experiments/R010/checks/readiness-v1.json','evidence/experiments/R010/READINESS.md'],'result':{'geometry_file_cases':64,'detailed_left_review_cases':1,'generation_ready_cases':0},'new_image_calls':0},
 {'step_id':'R010/S03','status':'DONE_DRAFT_REVIEW_PENDING','operation':'Prepare milestones, shared anchors, combo branches, action dependencies, deliverables and future parameter boundaries.','outputs':['ACTION_PRODUCTION_PLAN.md'],'new_image_calls':0}
]
with (r/'workflow-events.jsonl').open('x',encoding='utf-8') as f:
 for event in events:f.write(json.dumps({'recorded_at_utc':utc(),'actor':'root',**event},ensure_ascii=False)+'\n')
print(json.dumps({'actual_guide_cells':len(cases),'detailed_review_cases':1,'generation_ready_cells':0,'image_calls':0,'recorded_steps':3}))
