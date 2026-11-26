from pathlib import Path
import hashlib,json,sys
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'))
from record_workflow_step import record_event
event={'event_id':'R013-REVIEW-V001','round_id':'R013','actor':'root + astra_art_review','action':'atk01','direction':'NW','frame':'F05','stage':'frame_review','execution':'DONE','verdict':'FAIL',
 'operation':'V001左右鞋配對得到中等支持、鞋底斜勢恢復；小腿接縫仍有8／14px收窄，整格暫不採用。','reason':'同一位置中心只偏約1px，不能靠整層平移補寬；最後一次呼叫限局部calf，保護已改善腳型。',
 'inputs':[{'path':'evidence/experiments/R013/composites/R013-V001/NW-F05.png','kind':'FINAL_TRIAL_NOT_ACCEPTED'}],
 'outputs':[{'path':'evidence/experiments/R013/reviews/ASTRA-boots-A01.md','kind':'AI_REVIEW'},{'path':'evidence/experiments/R013/checks/boot-boundary-and-seams-A01.json','kind':'CHECK'}],
 'checks':[{'name':'左右鞋成對外觀','verdict':'REVIEW'},{'name':'小腿接縫','verdict':'FAIL','source':'evidence/experiments/R013/reviews/ASTRA-boots-A01.md'}],'owner_review':{'status':'NOT_REVIEWED','source':None},'run_label':'R013／非對稱左右鞋楦真實重畫'}
record_event(p,event)
path=p/'viewer/catalog.json';old=path.read_bytes();history=r/'history'/('catalog-reviewed-V001-'+hashlib.sha256(old).hexdigest()+'.json');history.write_bytes(old);cat=json.loads(old);v=next(v for v in cat['versions'] if v['id']=='R013-V001');v['label']='R013-V001 · 左右鞋配對改善／小腿接縫FAIL';f=v['directions']['NW']['frames'][0];f['verdict']='左右鞋配對有支持／小腿收窄接縫FAIL';f['note']='鞋型改善，前後脛接縫8/14px收窄仍未過；本版保留對照，最後一次僅修上方calf，不重畫腳。';f['sources'].append({'label':'Astra實際raw／成品複查','path':'../evidence/experiments/R013/reviews/ASTRA-boots-A01.md'});path.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
from build_stage_board import build
build(p);print('Recorded A01 partial improvement and seamFAIL; no owner acceptance.')
