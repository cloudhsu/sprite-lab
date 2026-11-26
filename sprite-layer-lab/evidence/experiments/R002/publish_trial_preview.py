"""Refresh the single local viewer from preserved experiment indexes."""
from pathlib import Path
import json,hashlib
from datetime import datetime,timezone
root=Path(__file__).resolve().parent;project=root.parents[2]
path=project/'viewer/catalog.json';catalog=json.loads(path.read_text(encoding='utf-8'))
assert not any(v['id'] in ['R002-FP01','R002-FP02'] for v in catalog['versions'])
with (root/'checks/catalog-before-fixed-parts.json').open('x',encoding='utf-8') as f:json.dump(catalog,f,ensure_ascii=False,indent=2)
for v in catalog['versions']:
    if v['id']=='R002-CALIB':
        v['status']='REVIEW_REQUIRED';v['note']='右手校準已產出；A04 僅供解剖參考，NW 八格固定部件試驗請切換 FP01／FP02。'
        for d in v.get('directions',{}).values():d['status']='NOT_GENERATED';d['note']=v['note']
for version in ['R002-FP01','R002-FP02']:
    index_path=root/'frame-layers'/version/'index.json';index=json.loads(index_path.read_text(encoding='utf-8'))
    note='NW 八格固定部件試驗；完整手劍先擺位、身體最後覆上。右手來源共用，尺度固定。身體未連動、肘部仍有接縫，尚待美術驗收。'
    frames=index['frames']
    for frame in frames:
        frame['verdict']='方法候選／肘部接縫待修／美術未驗收'
        frame['sources'].append({'label':'Astra 部件與接縫審查','path':f'../evidence/experiments/R002/reviews/{version}-ASTRA.md'})
    catalog['versions'].append({'id':version,'label':version+(' · NW 8格／固定部件初版' if version.endswith('01') else ' · NW 8格／肘部遮罩修正候選'),'method_version':'0.6 + FIXED-PARTS variant','status':'EXPERIMENTAL_REVIEW','record':'../evidence/experiments/R002/00_README.md','note':note,'models':{'orchestrator':'gpt-6-luna（請求值；沿用原 session）','tool':'image_gen__imagegen','image_model':None,'note':'未公開實際底層模型。此版本另以本機確定性部件變換合成，未新增產圖呼叫。'},'reference':{'image':'../evidence/experiments/R002/attempts/R002-RIGHT-CONTEXT-CALIB-A04/raw.png','note':'A04 右手解剖參考；不作 NW 鏡頭或劍長權威。','details':[{'image':'../evidence/experiments/R002/previews/RIGHT-A04-hand-detail.png','label':'A04 右手握姿近圖','note':'與角色右臂連接一起判讀掌根、拇指與四指。'},{'image':'../evidence/experiments/R002/attempts/R002-NW-K02-ARM-A01/raw.png','label':'K02 本次實際原始來源','note':'原始產圖保留；各模組只校準一次尺度，未逐格重畫手指。'},{'image':f'../evidence/experiments/R002/previews/{version}/NW-unoccluded-contact.png','label':'八格完整手劍／半透明身體','note':'先核對未遮擋來源；仍可見肘部接縫。'}]},'directions':{'NW':{'status':'EXPERIMENTAL_REVIEW','note':note,'sequence_label':'8格部件與遮擋循環／身體固定','frames':frames}},'preview_gif':f'../evidence/experiments/R002/previews/{version}/NW-cycle.gif','contact_sheet':f'../evidence/experiments/R002/previews/{version}/NW-contact.png','derived_from_index':{'path':index_path.relative_to(project).as_posix(),'sha256':hashlib.sha256(index_path.read_bytes()).hexdigest()},'owner_acceptance':'PENDING'})
path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'versions':[v['id'] for v in catalog['versions']],'url':'http://127.0.0.1:8765/viewer/#version=R002-FP02&direction=NW&frame=3'}))
