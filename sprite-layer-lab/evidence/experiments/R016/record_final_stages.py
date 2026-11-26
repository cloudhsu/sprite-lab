from pathlib import Path
import json,sys,hashlib
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'))
from record_workflow_step import record_event
read=lambda f:json.loads(f.read_text(encoding='utf-8'));rel=lambda f:f.relative_to(p).as_posix()
browser=r/'checks/browser-all-A02/report.json';assert read(browser)['status']=='PASS'
catpath=p/'action-catalog.json';old=catpath.read_bytes();cat=json.loads(old);action=next(v for v in cat['actions'] if v['id']=='atk01')
if action['trial_production']['version']!='R016-V002':
 (r/('history/action-catalog-before-final-'+hashlib.sha256(old).hexdigest()+'.json')).write_bytes(old);action.setdefault('trial_history',[]).append(action['trial_production']);action['trial_production']={'version':'R016-V002','directions_with_eight_frames':8,'shoulder_repaired_directions':6,'W_SW_retained_directions':2,'owner_accepted_directions':0,'source':'evidence/experiments/R016/outcome.json'};action['status']='EIGHT_DIRECTION_SHOULDER_REPAIR_PROTOTYPE_ART_REVIEW';action['purpose']='Overhead slash eight-direction trial complete; six-view independent pauldron over sleeve repair. Preserve known style/anatomy findings; not owner acceptance.';cat['version']+=1;catpath.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
ready=read(p/'review-readiness.json');ready['message']='R016-V002六向獨立肩甲覆袖根、W/SW原圖保留；NE雙銀邊、NW墨線等STYLE REVIEW，正式接受0。';(p/'review-readiness.json').write_text(json.dumps(ready,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for d in ['N','NE','E','SE','S','SW','W','NW']:
 common={'round_id':'R016','actor':'root','action':'atk01','direction':d,'execution':'DONE','verdict':'REVIEW','owner_review':{'status':'NOT_REVIEWED','source':None},'run_label':'R016／獨立肩甲 '+d,'inputs':['evidence/experiments/R016/contracts/selected-directions-v2.json'],'checks':[{'name':'RGBA_replay_scope_and_retention','verdict':'PASS','source':'evidence/experiments/R016/checks/selected-set-A02/replay-locality-export.json'},{'name':'art_and_anatomy','verdict':'REVIEW'}]}
 record_event(p,{**common,'event_id':'R016-FINAL-DESIGN-'+d,'frame':'CLIP','stage':'design','outputs':['evidence/experiments/R016/contracts/production-v1.json','action-timeline.json'],'operation':'沿用atk01共同八相位及745ms；本輪只修肩甲接合，W/SW沿用。','reason':'不重定義動作或把單肩修正當成所有人體細節通過。'})
 for i in range(1,9):
  key=f'F{i:02}';recipe=r/f'composites/R016-V002/{d}-{key}.json';png=recipe.with_suffix('.png')
  if d in ['W','SW']:
   for stage in ['guide','generate','register']:
    record_event(p,{**common,'event_id':f'R016-REUSE-{d}-{key}-{stage}','frame':key,'stage':stage,'outputs':[rel(png),rel(recipe)],'operation':'沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。','reason':'將依存來源標成歷史reuse，不能把它算成本輪新call或新人工檢視。','new_image_calls':0,'reuse_of_round':'R015'})
  record_event(p,{**common,'event_id':f'R016-FINAL-COMPOSE-{d}-{key}','frame':key,'stage':'compose','outputs':[rel(png),rel(recipe)],'operation':'最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。','reason':'最終像素與來源有可回讀身分；不把機械PASS當美術接受。'})
  record_event(p,{**common,'event_id':f'R016-FINAL-FRAME-REVIEW-{d}-{key}','frame':key,'stage':'frame_review','outputs':[rel(png),'evidence/experiments/R016/ASSESSMENT.md','evidence/experiments/R016/checks/heuristics-A02/DISPOSITION.json'],'operation':'六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。','reason':'明確分開新肩甲實看、歷史reuse、程式旗標與使用者NOT_REVIEWED。'})
 seq=r/f'composites/R016-V002/{d}-sequence.json';checks=common['checks']+[{'name':'sequence_playback','verdict':'PASS','source':rel(browser)}]
 record_event(p,{**common,'event_id':'R016-FINAL-SEQUENCE-'+d,'frame':'CLIP','stage':'sequence_review','frame_coverage':[f'F{i:02}' for i in range(1,9)],'checks':checks,'outputs':[{'path':rel(seq),'kind':'SEQUENCE_MANIFEST'},rel(browser)],'operation':'瀏覽器實播兩輪並核對八格hash／相位順序、固定pivot及745ms時間；圖像接合另依逐格審查。','reason':'播放排程及讀圖通過，美術及真人接受另記。'})
 record_event(p,{**common,'event_id':'R016-ARCHIVE-TRIAL-'+d,'frame':'CLIP','stage':'archive','archive_scope':'TRIAL','checks':checks,'outputs':['evidence/experiments/R016/outcome.json','evidence/experiments/R016/STATISTICS.md','evidence/experiments/R016/ASSESSMENT.md'],'operation':'保存本向實際來源、mask、配方、失敗與去留理由；C001完整性另外由inventory逐檔回讀。','reason':'試作留存完成，正式美術接受仍0。'})
print('Recorded final64,8sequences,8trialarchives;owneracceptance0')
