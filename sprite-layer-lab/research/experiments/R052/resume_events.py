"""Finish only event recording after preserved enum rejection; never regenerate pixels."""
import sys,json
from prepare import BASE,APP,read
sys.path.insert(0,str(APP/'tools'))
from record_workflow_step import record_event
r=read(BASE/'checks/source-attribution.json');assert len(r['diagnostics'])==18
prefix='evidence/experiments/R052/'
for event_id,stage,verdict,operation,outputs in [('R052-S02-GENERATE-NA','generate','NOT_APPLICABLE','0產圖、0新美術候選；修正記錄狀態值，不重跑診斷',[prefix+'inputs/hold-before.json',prefix+'checks/recorder-state-rejection.json']),('R052-S03-ATTRIBUTION','compose','PASS','六單層／六prefix／六omit，沿完整父臂及歷史scope追來源',[prefix+'checks/source-attribution.json',prefix+'previews/attribution4x-teal.png'])]:
    record_event(APP,{'event_id':event_id,'round_id':'R052','actor':'root','action':'atk01','direction':'S','frame':'F02','stage':stage,'execution':'DONE','verdict':verdict,'operation':operation,'reason':'保留18診斷及失敗收據；只補正式列舉的事件，不把診斷當候選','inputs':[prefix+'inputs/source-index.json'],'outputs':outputs,'checks':[],'owner_review':{'status':'NOT_REVIEWED','source':None}})
from build_stage_board import build
build(APP)
print(json.dumps({'status':'R052_EVENTS_COMPLETED_WITHOUT_PIXEL_RERUN','diagnostic_PNGs':18,'fixed_samples':r['sample_count'],'line_deficit_points':[(v['xy'],v['alpha_deficit_vs_complete']) for v in r['fixed_samples'] if v['kind']=='line']}))
