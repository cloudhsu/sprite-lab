from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();rows=[]
sys.path.insert(0,str(p/'tools'));from resolve_image_source import resolve_image_source
for job in sorted((r/'attempts').iterdir()):
 inp=json.loads((job/'inputs.json').read_text());entry={'attempt':job.name,'direction':inp['direction'],'role':inp['role'],'status':'PLANNED','backing_image_model':None}
 if (job/'request.json').exists():entry['status']='RUNNING'
 if (job/'execution.json').exists():
  exe=json.loads((job/'execution.json').read_text());entry.update({'status':'RAW_RETURNED' if exe.get('raw_exists') else 'NO_IMAGE','execution':exe})
  if exe.get('raw_exists'):
   response=json.loads((job/'response.txt').read_text());source,provenance=resolve_image_source(job);entry['source_provenance']=provenance;entry['exact_raw_source_hash_match']=sha(job/'raw.png')==sha(source);entry['raw_sha256']=sha(job/'raw.png');entry['backing_image_model']=response.get('exact_backing_image_model_if_exposed')
 rows.append(entry)
completed=[v for v in rows if 'execution' in v];calls=len(completed);returned=sum(v['status']=='RAW_RETURNED' for v in completed);sequences=list((r/'composites').glob('*/*-sequence.json'));dirs={}
for source in sorted(sequences,key=lambda f:f.stat().st_mtime):
 m=json.loads(source.read_text());dirs[m['direction']]={'candidate':source.parent.name,'logical_frames':len(m['frames']),'APNG_ms':m['total_duration_ms'],'source':source.relative_to(p).as_posix()}
record={'recorded_at_utc':datetime.now(timezone.utc).isoformat(),'completed_calls':calls,'raw_returned_calls':returned,'no_image_calls':calls-returned,'running_calls':sum(v['status']=='RUNNING' for v in rows),'elapsed_call_seconds_sum':sum(v['execution'].get('elapsed_seconds',0) for v in completed),'underlying_image_model':None,'luna_orchestrator_requested':'gpt-6-luna','actual_art_acceptance':'NOT_REVIEWED','owner_reported_new_findings':0,'directions_with_written_eight_frame_candidates':dirs,'calls':rows}
dest=r/'checks/current-production-status.json';dest.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
md=['# R015 實驗統計','',f'文件狀態：WORKING｜統計時間UTC {record["recorded_at_utc"]}','',f'- 已完成實際呼叫：{calls}；有回原圖：{returned}；無圖：{calls-returned}；呼叫中：{record["running_calls"]}。尚未呼叫的計畫不計入次數。',f'- 回圖呼叫耗時合計：{record["elapsed_call_seconds_sum"]:.1f}秒；這是串行呼叫時間，不是實測費用。',f'- 新方向已有八格候選：{len(dirs)}/7；中間合成版本不重複計成新產圖。','- 使用者正式接受：0；本輪使用者新找出的缺陷：0（尚未收到本輪逐格回饋）。root/Astra發現另列，不能冒充真人驗收。','- 底層影像模型未公開；gpt-6-luna是執行代理請求值。','', '| 嘗試 | 方向／來源 | 呼叫結果 |','| --- | --- | --- |']
md += [f'| [{v["attempt"]}](attempts/{v["attempt"]}/prompt.txt) | {v["direction"]}/{v["role"]} | {v["status"]} |' for v in rows]
md+=['','## 成功／失敗的計算界線','','有回原圖是工具呼叫成功，不代表美術合格。BODY放大、N/F05錯向、N/F03投影刃長、局部mask接縫分項保留在[來源判讀表](reviews/attempt-verdicts.json)與流程演進。機器旗標須列檢查單位與設定，真正視覺缺陷、規則誤報、看不清的UNKNOWN分開；技術QC完成後追加最終統計，不預填通過。','','[逐步流程](WORKFLOW.md) · [實際呼叫與來源hash](checks/current-production-status.json)']
(r/'STATISTICS.md').write_text('\n'.join(md)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in record.items() if k not in ['calls','directions_with_written_eight_frame_candidates']}))
