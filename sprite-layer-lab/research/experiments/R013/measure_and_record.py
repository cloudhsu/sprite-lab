"""Retain observed boot boundaries and real guide/generation/composition stages."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
import numpy as np
from PIL import Image
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
job=r/'attempts/R013-NW-F05-PAIRED-BOOTS-A01';raw=job/'raw.png'
images={'old_target':r.parent/'R009/inputs/boot-edit-target.png','new_guide':r/'guides/boot-pair-edit-target.png','actual_raw':raw}
samples={}
for name,path in images.items():
 alpha=np.array(Image.open(path).convert('RGBA'))[:,:,3];rows={}
 for side,xs in [('L',[210,280,350]),('R',[840,920,1000])]:
  ys=[]
  for x in xs:
   pixels=np.flatnonzero(alpha[:,x]>=160);ys.append(int(pixels[-1]) if pixels.size else None)
  rows[side]={'x':xs,'sole_boundary_y':ys,'first_last_delta_y':ys[-1]-ys[0] if ys[0] is not None and ys[-1] is not None else None}
 samples[name]={'path':path.relative_to(p).as_posix(),'sha256':sha(path),'samples':rows}
prior=Image.open(r.parent/'R008/composites/R008-V002/NW-F05.png').convert('RGBA');new=Image.open(r/'composites/R013-V001/NW-F05.png').convert('RGBA')
seams={}
for side,box in [('L',[370,837,482,927]),('R',[632,895,748,977])]:
 values=[]
 for y in range(box[1]-3,box[1]+18):
  row={'y':y}
  for label,image in [('old',prior),('new',new)]:
   a=np.asarray(image)[y,box[0]:box[2],3];xs=np.flatnonzero(a>128);row[label]=[int(xs[0]+box[0]),int(xs[-1]+box[0])] if xs.size else None
  values.append(row)
 seams[side]=values
measurement={'created_at_utc':datetime.now(timezone.utc).isoformat(),'coordinate_scope':'1254pairedworkingsheet;allfixedxsandalpha>=160;boundaryproxiesnotjoints/contacttruth','samples':samples,'final_native_seam_rows':seams,'limits':'Noautomaticshoe-sideinference;differentlastcurvescanremovefixedxsamples;oldandnewvaluesretained,nocriterionrelaxation.'}
(r/'checks/boot-boundary-and-seams-A01.json').write_text(json.dumps(measurement,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
execution=json.loads((job/'execution.json').read_text(encoding='utf-8'));response=json.loads((job/'response.txt').read_text(encoding='utf-8'))
assert sha(raw)==sha(Path(response['raw_source']))
prompt=(job/'prompt.txt').read_text(encoding='utf-8');actual=response.get('actual_submitted_prompt','')
putative={'image_calls_returned':1,'no_image_calls':0,'elapsed_seconds':execution['elapsed_seconds'],'raw_sha256':sha(raw),'exact_call_source_hash_matches':True,'reported_prompt_matches_authored':actual==prompt,'body_matches_ignoring_terminal_newline':actual.rstrip('\n')==prompt.rstrip('\n'),'backing_image_model':response.get('exact_backing_image_model_if_exposed')}
(r/'checks/call-provenance-A01.json').write_text(json.dumps(putative,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
sys.path.insert(0,str(p/'tools'));from record_workflow_step import record_event
def E(path,kind='RECORD'):return {'path':path,'kind':kind}
base={'round_id':'R013','actor':'root + sameLuna (raw) + sameAstra (review)','action':'atk01','direction':'NW','frame':'F05','owner_review':{'status':'NOT_REVIEWED','source':None},'run_label':'R013／非對稱左右鞋楦真實重畫'}
events=[
 {'event_id':'R013-GUIDE-001','stage':'guide','execution':'DONE','verdict':'REVIEW','operation':'建立具有內外側差異的一對鞋楦，保留踝位、腿姿及NW相機；Astra允許單次實圖試產。','reason':'R009兩鞋同側讀法缺少模型證據。新導引仍保留鞋底圖像定位偏差，不能當成品通過。',
  'inputs':[E('evidence/experiments/R013/contracts/trial-v1.json')],'outputs':[E('evidence/experiments/R013/guides/boot-pair-edit-target.png','GUIDE_ONLY'),E('evidence/experiments/R013/guides/paired-lasts-multiview.png','GUIDE_ONLY'),E('evidence/experiments/R013/reviews/ASTRA-asymmetric-boot-guide.md','AI_REVIEW')],'checks':[{'name':'導引側別與投影','verdict':'REVIEW'}]},
 {'event_id':'R013-GENERATE-A01','stage':'generate','execution':'DONE','verdict':'REVIEW','operation':'同一Luna依實際新導引回傳一張雙靴RGBA；190.4秒，尚待raw與成品美術複查。','reason':'真正新圖，未用3D渲染代替人物；兩次新上限已用1，原R009失敗預算保留。',
  'inputs':[E('evidence/experiments/R013/attempts/R013-NW-F05-PAIRED-BOOTS-A01/prompt.txt','PROMPT'),E('evidence/experiments/R013/attempts/R013-NW-F05-PAIRED-BOOTS-A01/inputs.json','INPUTS')],
  'outputs':[E('evidence/experiments/R013/attempts/R013-NW-F05-PAIRED-BOOTS-A01/raw.png','AI_RAW'),E('evidence/experiments/R013/attempts/R013-NW-F05-PAIRED-BOOTS-A01/execution.json','EXECUTION'),E('evidence/experiments/R013/checks/call-provenance-A01.json','CHECK')],'checks':[{'name':'精確工具來源hash','verdict':'PASS','source':'evidence/experiments/R013/checks/call-provenance-A01.json'}]},
 {'event_id':'R013-COMPOSE-V001','stage':'compose','execution':'DONE','verdict':'PASS','operation':'R013-V001在新的透明畫布貼五個正式2D來源層；區外0變動、guide0、重播0、新鞋不裁切。','reason':'只修雙靴，動作／雙手／BODY區外保留。技術可重播不代表鞋別、投影或接縫已通過。',
  'inputs':[E('evidence/experiments/R013/composites/R013-V001/NW-F05.json','RECIPE')],
  'outputs':[E('evidence/experiments/R013/composites/R013-V001/NW-F05.png','FINAL_TRIAL_NOT_ACCEPTED'),E('evidence/experiments/R013/checks/R013-V001/clean-export-and-replay.json','CHECK'),E('evidence/experiments/R013/previews/R013-V001/new-top-old-bottom-dark-light.png','CONTRAST_PREVIEW')],
  'checks':[{'name':'純2D重播與區外不變','verdict':'PASS','source':'evidence/experiments/R013/checks/R013-V001/clean-export-and-replay.json'}]}
]
for event in events:record_event(p,{**base,**event})
from build_stage_board import build
build(p)
print(json.dumps({'source_match':True,'events':len(events),'boundary_samples':{k:v['samples'] for k,v in samples.items()},'image_calls':1},ensure_ascii=False))
