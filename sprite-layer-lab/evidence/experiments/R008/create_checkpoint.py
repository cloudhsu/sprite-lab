from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
qa=json.loads((root/'checks/browser-A01.json').read_text(encoding='utf-8'));assert qa['status']=='PASS'
paths=sorted(p for p in root.rglob('*') if p.is_file() and not any(k in p.relative_to(root).parts for k in ['checkpoints','__pycache__']))
files=[{'path':p.relative_to(root).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in paths]
extra=[project/'METHOD.md',project/'viewer/catalog.json',project/'viewer/app.js',project/'viewer/workflow-build.json',project/'runtime/generation-hold.json']
folder=root/'checkpoints/C001';folder.mkdir(parents=True,exist_ok=False)
inventory={'id':'R008-C001','created_at_utc':datetime.now(timezone.utc).isoformat(),'record_type':'trial_cutoff_inventory',
 'art_status':'MODEL_TRIAL_NOT_FINAL_CANDIDATE','new_image':'R008-V002/NW/F05','image_calls':2,
 'files':files,'current_project_files':[{'path':p.relative_to(project).as_posix(),'sha256':sha(p)} for p in extra],
 'source_raws_retained':True,'failed_guide_and_BUILD_crash_records_retained':True,'original_layout_FAIL_and_QC_flags_retained':True,
 'browser_check':'PASS actual9stages/17source_links/new3Dmodel/mobile/reportlinks','underlying_image_model':None}
with (folder/'inventory.json').open('x',encoding='utf-8') as f:json.dump(inventory,f,ensure_ascii=False,indent=2);f.write('\n')
with (folder/'README.md').open('x',encoding='utf-8') as f:f.write('# R008 C001試產檢查點\n\n最新版R008-V002是真實BODY回圖加手部局部風格回圖，單格F05、三個實際圖層。raw、參考、prompt、JSON回報、mask、變換、合成、原失敗及Astra審查均保留。這不是美術通過或八格完成。\n\n[inventory.json](inventory.json)保存此時間切面的SHA。後續修正另建版本，不把當時FAIL改成PASS。\n')
print(json.dumps({'checkpoint':str(folder),'retained_round_files':len(files),'art_status':'TRIAL','browser':'PASS'}))
