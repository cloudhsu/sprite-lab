from pathlib import Path
import json,sys
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path[:0]=[str(p/'tools'),str(r)];from record_workflow_step import record_event
from compose_direction import stage
version='R015-V001';read=lambda f:json.loads(f.read_text(encoding='utf-8'));browser=r/'checks/browser-all-A02/report.json';assert read(browser)['status']=='PASS'
for d in ['N','NE','E','SE','S','SW','W']:
 for i in range(1,9):
  key=f'F{i:02}';recipe=r/f'composites/{version}/{d}-{key}.json'
  stage(d,key,'register',[recipe,r/'checks/selected-set-A01/replay-and-atlas.json'],'選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。',[{'name':'RGBA_replay','verdict':'PASS','source':'evidence/experiments/R015/checks/selected-set-A01/replay-and-atlas.json'},{'name':'actual_2D_skeleton','verdict':'NOT_RUN'}],tag=version)
  stage(d,key,'frame_review',[r/f'composites/{version}/{d}-{key}.png',r/'reviews/ASTRA-final-eight-directions.md',r/'ASSESSMENT.md'],'root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。',[{'name':'heuristic_flags_disposition','verdict':'REVIEW','source':'evidence/experiments/R015/checks/selected-set-A01/QC-DISPOSITION.json'},{'name':'finger_and_shoe_side','verdict':'UNKNOWN'}],tag=version)
 seq=r/f'composites/{version}/{d}-sequence.json';common={'round_id':'R015','actor':'root','action':'atk01','direction':d,'frame':'CLIP','execution':'DONE','verdict':'REVIEW','owner_review':{'status':'NOT_REVIEWED','source':None},'run_label':'R015／atk01 '+d+'完整八格','inputs':['evidence/experiments/R015/contracts/selected-directions-v1.json'],'checks':[{'name':'sequence_playback','verdict':'PASS','source':'evidence/experiments/R015/checks/browser-all-A02/report.json'},{'name':'anatomy_and_art','verdict':'REVIEW'}]}
 record_event(p,{**common,'event_id':f'R015-FINAL-SEQUENCE-{d}','stage':'sequence_review','frame_coverage':[f'F{i:02}' for i in range(1,9)],'outputs':[{'path':seq.relative_to(p).as_posix(),'kind':'SEQUENCE_MANIFEST'},'evidence/experiments/R015/checks/browser-all-A02/report.json'],'operation':'8格實播兩輪，來源hash與順序、每向745ms及固定落點／保留完整圖層核對。','reason':'播放與時間通過，美術和使用者接受獨立。'})
 record_event(p,{**common,'event_id':f'R015-ARCHIVE-TRIAL-{d}','stage':'archive','archive_scope':'TRIAL','outputs':['evidence/experiments/R015/outcome.json','evidence/experiments/R015/STATISTICS.md','evidence/experiments/R015/ASSESSMENT.md'],'operation':'保留本向八格來源、所有失敗及採用配方，列入R015-C001本機試產封存。','reason':'不是正式美術接受，不列accepted direction；NW沿舊輪，不重複算新製。'})
print('Recorded7newdirectionregistrations/reviews/sequences/archives;owneraccepted0.')
