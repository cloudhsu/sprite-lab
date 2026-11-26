"""Publish scoped review outcomes, keep all failures, and close call allowances."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();sys.path.insert(0,str(p/'tools'))
from record_workflow_step import record_event
def E(path,kind='RECORD'):return {'path':path,'kind':kind}
def rel(path):return path.relative_to(p).as_posix()
base={'round_id':'R013','actor':'root + astra_art_review','action':'atk01','direction':'NW','frame':'F05','owner_review':{'status':'NOT_REVIEWED','source':None},'run_label':'R013／非對稱左右鞋楦真實重畫'}
job=r/'attempts/R013-NW-F05-CALF-JOINS-A02';response=json.loads((job/'response.txt').read_text(encoding='utf-8'));assert sha(job/'raw.png')==sha(Path(response['raw_source']))
events=[
 {'event_id':'R013-GENERATE-A02','stage':'generate','execution':'DONE','verdict':'REVIEW','operation':'第2／最後一次真實回圖修小腿寬度，175.65秒；最終只採凍結calf bands，腳型保留A01。','reason':'初稿參考帶含舊鞋面尖翅，Astra攔下後改乾淨原calf片段才呼叫；2/2已滿，不再重產。',
  'inputs':[E(rel(job/'prompt.txt'),'PROMPT'),E(rel(job/'inputs.json'),'INPUTS')],'outputs':[E(rel(job/'raw.png'),'AI_RAW'),E(rel(job/'execution.json'),'EXECUTION')],'checks':[{'name':'精確回圖來源hash','verdict':'PASS'}]},
 {'event_id':'R013-COMPOSE-V002','stage':'compose','execution':'DONE','verdict':'PASS','operation':'A01配對鞋型加A02指定calf bands，所有band外像素對V001完全相同。','reason':'生成與採用範圍分開，避免修接縫時改壞鞋別。',
  'inputs':[E('evidence/experiments/R013/contracts/calf-refinement-v2.json')],'outputs':[E('evidence/experiments/R013/composites/R013-V002/NW-F05.png','FINAL_TRIAL_NOT_ACCEPTED'),E('evidence/experiments/R013/checks/R013-V002/calf-only-delta.json','CHECK')],'checks':[{'name':'band外不變','verdict':'PASS','source':'evidence/experiments/R013/checks/R013-V002/calf-only-delta.json'}]},
 {'event_id':'R013-REVIEW-V002','stage':'frame_review','execution':'DONE','verdict':'FAIL','operation':'V002前脛改善，後脛仍11px缺寬與外緣跳變，未通過；A01鞋型保留。','reason':'不以兩次預算用完來放寬接縫標準。只允許有來源的微小零生成接縫重接。',
  'inputs':[E('evidence/experiments/R013/composites/R013-V002/NW-F05.png','FINAL_TRIAL_NOT_ACCEPTED')],'outputs':[E('evidence/experiments/R013/reviews/ASTRA-boots-A02-final.md','AI_REVIEW')],'checks':[{'name':'後脛接縫','verdict':'FAIL'}]},
 {'event_id':'R013-COMPOSE-V003','stage':'compose','execution':'DONE','verdict':'PASS','operation':'零生成：六列已核實舊calf墨線／衣料來源片段作小範圍重接，改85像素。','reason':'每列來源／整條位移／左側混合都可追溯；沒有畫新鞋、拉骨或移靴；區外像素不變。',
  'inputs':[E('evidence/experiments/R013/checks/R013-V003/source-strip-provenance.json','RECIPE')],'outputs':[E('evidence/experiments/R013/composites/R013-V003/NW-F05.png','FINAL_TRIAL_NOT_ACCEPTED'),E('evidence/experiments/R013/checks/R013-V003/source-strip-replay.json','CHECK')],'checks':[{'name':'85像素內修正／重播0／區外0','verdict':'PASS','source':'evidence/experiments/R013/checks/R013-V003/source-strip-replay.json'}]},
 {'event_id':'R013-REVIEW-V003','stage':'frame_review','execution':'DONE','verdict':'REVIEW','operation':'V003後脛尖角／透明缺口已閉合、局部修復可用，左右鞋配對支持保留；仍有投影取樣殘差與極小材質銜接痕。','reason':'只支持這格的鞋型／局部接縫改善。未宣告完整人物／全方向驗收，原RIGHT軸REVIEW、BODY原布局FAIL及自動fringe旗標不清除。',
  'inputs':[E('evidence/experiments/R013/composites/R013-V003/NW-F05.png','FINAL_TRIAL_NOT_ACCEPTED')],'outputs':[E('evidence/experiments/R013/reviews/ASTRA-boots-V003-source-rejoin.md','AI_REVIEW'),E('evidence/experiments/R013/previews/R013-V003/before-top-after-bottom-dark-light.png','CONTRAST_PREVIEW')],
  'checks':[{'name':'後脛外輪廓局部重接','verdict':'PASS','source':'evidence/experiments/R013/reviews/ASTRA-boots-V003-source-rejoin.md'},{'name':'足底相對原圖像定位','verdict':'REVIEW'},{'name':'使用者新圖審閱','verdict':'NOT_RUN'}]}
]
for event in events:record_event(p,{**base,**event})
path=p/'viewer/catalog.json';old=path.read_bytes();(r/'history'/('catalog-before-final-reviews-'+hashlib.sha256(old).hexdigest()+'.json')).write_bytes(old);cat=json.loads(old)
for version in ['R013-V002','R013-V003']:
 v=next(v for v in cat['versions'] if v['id']==version);f=v['directions']['NW']['frames'][0]
 if version.endswith('002'):
  v['label']=version+' · 配對保留／後脛接縫仍FAIL';f['verdict']='A02後脛接縫FAIL／腳型保持A01'
 else:
  v['label']=version+' · 配對鞋型＋局部後脛接縫修正';f['verdict']='左右鞋配對有支持／後脛局部修復可用／投影殘差保留'
 f['note']='A01鞋型＋A02小腿局部；V003另重接6列既有AI衣料／墨線，新增生圖0。整格仍是單格試產、未經使用者接受。'
 for item in f['diagnostics']:
  if item['id']=='raw':item['label']='A02小腿回圖／只採指定calf區'
 f['diagnostics'].append({'id':'base-shoes','label':'A01鞋型來源／鞋頭足弓鞋底保留','image':'../evidence/experiments/R013/attempts/R013-NW-F05-PAIRED-BOOTS-A01/raw.png'})
 for label,reference in [('A01鞋型prompt','attempts/R013-NW-F05-PAIRED-BOOTS-A01/prompt.txt'),('A01鞋型原圖','attempts/R013-NW-F05-PAIRED-BOOTS-A01/raw.png'),('A02實際複查','reviews/ASTRA-boots-A02-final.md'),('V003零生成實圖複查','reviews/ASTRA-boots-V003-source-rejoin.md')]:f['sources'].append({'label':label,'path':'../evidence/experiments/R013/'+reference})
 idx=r/'composites'/version/'index.json';oldindex=idx.read_bytes();(r/'history'/('index-'+version+'-'+hashlib.sha256(oldindex).hexdigest()+'.json')).write_bytes(oldindex);idx.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
path.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
holdpath=p/'runtime/generation-hold.json';old=holdpath.read_bytes();(r/'history'/('hold-after-trials-'+hashlib.sha256(old).hexdigest()+'.json')).write_bytes(old);hold=json.loads(old)
for name in ['R013-NW-F05-PAIRED-BOOTS-A01','R013-NW-F05-CALF-JOINS-A02']:
 hold.get('allowed_trial_jobs',{}).pop(name,None)
 if name not in hold.setdefault('completed_trial_jobs',[]):hold['completed_trial_jobs'].append(name)
hold['note']='R013 two image calls complete. V003 is zero-generation sourced strip composition; no more R013 regeneration.';holdpath.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
from build_stage_board import build
build(p)
print('Final scoped reviews and V003 sources published;2calls consumed, no owner acceptance inferred.')
