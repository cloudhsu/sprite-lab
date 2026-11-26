"""Reconcile current authority/views, retaining prior bytes; never edit raw trials."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
r=Path(__file__).resolve().parent;p=r.parents[2]
def update(path,text):
 old=path.read_bytes() if path.exists() else b'';new=text.encode('utf-8')
 if old==new:return
 if old:
  snap=r/'history/current-records'/(path.stem+'-'+hashlib.sha256(old).hexdigest()+path.suffix)
  snap.parent.mkdir(parents=True,exist_ok=True)
  if not snap.exists():snap.write_bytes(old)
 path.write_bytes(new)
m=(p/'METHOD.md').read_text(encoding='utf-8')
m=m.replace('版本：0.14｜狀態：PROPOSED／人物候選阻擋｜日期：2026-11-18','版本：0.15｜狀態：WORKING／貼圖流程已驗證、完整人物候選0｜日期：2026-11-19',1)
m=m.replace('用途：討論並準備最小試產','用途：單格分層方法與八方向八格製作規則',1)
m=m.replace('六／八格仍待選擇','每方向八格，以action-timeline.json為當前相位權威',1)
old=next(line for line in m.splitlines() if line.startswith('當前狀態：'))
m=m.replace(old,'當前狀態：R009核對了單格NW/F05：3D只作定位，最終在新透明畫布貼正式2D圖層，兩版guide像素輸入0／重播差異0／靴區外差異0。方靴在AI BODY來源，兩次局部修補改善造型但投影仍FAIL；不列為正式候選。使用者認為當前動作沒有明顯問題，保留主斬姿勢；這不是其他63格或全部美術接受。RIGHT劍軸REVIEW、R008原始BODY布局FAIL及R005/R006否決都保留。[單格八步閱讀版](SINGLE_FRAME_WALKTHROUGH.md) · [R009實際流程](evidence/experiments/R009/WORKFLOW.md)。',1)
old=next(line for line in m.splitlines() if line.startswith('世界位移由引擎'))
m=m.replace(old,'世界位移交由遊戲引擎，本地揮劍的弓步、髖轉與重心位移留在格內；固定pivot不等於把腳釘死。當前採八格：平常持劍、抬肘蓄力、舉劍過頭、前踏啟斬、主斬、隨揮、回收、回原站姿。相位與時長唯一權威為[action-timeline.json](action-timeline.json)。初始六／八格討論留在歷史版本，不再當目前未決；若日後比較幀數，另凍結同總時長試驗。',1)
m=m.replace('完整六／八格節奏','正式人物八格連續性')
if '## 0.15 ' not in m:
 m+='''

## 0.15 定位預覽與正式像素分離

定位預覽可以含3D色塊、骨架、深度或座標字樣。登錄完成後，每層凍結原始來源hash、裁圖原點、完整變換、實際錨點／不確定性、alpha／可見遮罩及疊序。正式輸出另建全透明畫布，只讀正式2D部件、已驗證的mask與座標；拒絕guide/debug raster角色及已知guide hash。不能以含3D的定位預覽直接輸出，也不能將AI來源本身仿出的方塊風格誤判為3D露底。

補丁須清除整個採用範圍的舊RGBA，連同新輪廓外透明一起替換；不得只alpha覆蓋而留下舊角。深度遮罩只解決部件前後，不把正式輪廓硬剪成方塊。圖層數不限，疊序逐方向／逐相位取得，交叉時必要拆層或用驗證過的可見遮罩。

最終圖需記錄實際像素讀取來源與輸出hash、全RGBA重播、補丁區外不變、已知guide注入拒絕、深淺背景接縫／alpha與原生尺寸可讀性。這些機械通過與動作、手別、投影、自然度、造型、使用者接受分開。不用角色來源純淨的PASS代替美術FAIL；兩次針對性生成失敗後停止該試驗，先診斷導引，不無限改prompt。

R009只驗單格流程，未完成新一套動作。下一階段依[EXPERIMENT_PLAN.md](EXPERIMENT_PLAN.md)先完成NW八格並檢查首尾，再逐方向擴成64邏輯格。F08若共用F01如實計數，不冒充獨立生成；不以鏡像變出右手持劍的另一方向。
'''
update(p/'METHOD.md',m)
plan=(p/'EXPERIMENT_PLAN.md').read_text(encoding='utf-8')
plan=plan.replace('版本：0.10｜狀態：PROPOSED／手部基礎待補證｜日期：2026-11-18','版本：0.11｜狀態：WORKING／單格流程至八方向八格｜日期：2026-11-19',1)
plan=plan.replace('目前方法來源：[METHOD.md](METHOD.md) 0.13','目前方法來源：[METHOD.md](METHOD.md) 0.15',1)
plan=plan.replace('不回寫為0.13','不回寫為當前方法版本',1)
marker='## R000 方法設計'
current='''## 當前決定與後續範圍（2026-11-19）

使用者要求先清楚說明單格，確認後完成整個動作八方向。當前採8方向×8格，共64邏輯格；不是仍待選擇6／8格。動作／時長由action-timeline.json唯一維護；世界移動由引擎負責，格內保留弓步與髖轉。使用者正評適用目前主斬，不等於全64格美術接受。

R009已驗證定位畫布與乾淨輸出分離，兩次靴部局部產圖均未通過原投影；來源純淨通過不覆蓋美術失敗。先補靴型導引、RIGHT刃柄剛直軸與最終alpha缺口，再為NW八相位補全可讀腕掌／完整劍／足部與遮擋資料。現有R004八方向幾何底稿，不代表另外63格已有R008/F05那樣的細指掌證據。

執行順序：NW完整八格→相鄰格與F08→F01循環檢查→SE驗證反向遮擋→E、W、N、S、NE、SW逐方向完成。每格圖層數不限，同相位用同一3D動作、逐方向投影與深度，不以鏡像改手；沿用同一Luna、同一Astra與同一viewer。每輪先凍結可審查的輸入與有界重試，保留全流程，已授權範圍內不重問使用者是否繼續。

64是邏輯交付格；F08若共用F01需顯式標記，最多56個不同姿勢資產，獨立呼叫／共用素材另計。逐格、逐段、整套的通過分開報。遊戲實際顯示尺寸仍需指定並做可讀性檢查；1254實驗畫布不冒充最終遊戲尺寸。

[單格閱讀說明](SINGLE_FRAME_WALKTHROUGH.md) · [後續執行閱讀視圖](evidence/experiments/R009/ROADMAP.md) · [R009結果](evidence/experiments/R009/STATISTICS.md)

以下各輪是當時的規劃及演化歷史；「尚未執行」「六／八未決」等原敘述只適用該段當時，不作目前進度。

'''
if '## 當前決定與後續範圍' not in plan:plan=plan.replace(marker,current+marker,1)
update(p/'EXPERIMENT_PLAN.md',plan)
entry=(p/'00_START_HERE.md').read_text(encoding='utf-8')
entry=entry.replace('版本：0.9｜狀態：WORKING／人物候選阻擋｜日期：2026-11-18','版本：0.10｜狀態：WORKING／單格流程已驗證，人物候選0｜日期：2026-11-19',1)
old=next(line for line in entry.splitlines() if line.startswith('最新真實新圖：'))
entry=entry.replace(old,'先看[單格NW/F05八步說明](SINGLE_FRAME_WALKTHROUGH.md)與[可讀流程HTML](http://127.0.0.1:8765/viewer/?view=workflow)。最新真實新圖：[R009-V002／NW／F05](http://127.0.0.1:8765/viewer/#version=R009-V002&direction=NW&frame=0&inspection=final)，是保留的修靴失敗診斷，非更佳定稿。兩次回圖／兩版正式五層，guide像素0、重播0、靴區外0；原動作未改，投影FAIL不清除。[R009流程與統計](evidence/experiments/R009/00_README.md)。',1)
entry=entry.replace('八方向，每方向六或八格','八方向，每方向八格')
entry=entry.replace('已執行R001至R004的探索','已執行R001至R009的探索')
update(p/'00_START_HERE.md',entry)
for version in ['R009-V001','R009-V002']:
 path=r/'composites'/version/'index.json';v=json.loads(path.read_text(encoding='utf-8'))
 v.update({'label':version+' · 修靴失敗診斷／造型改善，投影未通過','method_version':'0.15','quality_verdict':'BOOT_PROJECTION_FAIL','review_ready':False})
 f=v['directions']['NW']['frames'][0]
 f['verdict']='來源純淨PASS／雙靴投影FAIL／保留主斬動作'
 f['note']='只讀正式2D層，靴區外逐像素不變；本版鞋底投影未通過，不能以新版當定稿。'
 f['sources']+=[{'label':'雙靴投影實圖複核','path':'../evidence/experiments/R009/reviews/ASTRA-boots-'+('A01' if version.endswith('001') else 'A02')+'.md'}] if not any(s['label']=='雙靴投影實圖複核' for s in f['sources']) else []
 update(path,json.dumps(v,ensure_ascii=False,indent=2)+'\n')
 catpath=p/'viewer/catalog.json';cat=json.loads(catpath.read_text(encoding='utf-8'))
 cat['versions']=[v if item['id']==version else item for item in cat['versions']]
 update(catpath,json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
holdpath=p/'runtime/generation-hold.json';hold=json.loads(holdpath.read_text(encoding='utf-8'))
for name in ['R009-NW-F05-BOOT-STYLE-A01','R009-NW-F05-BOOT-STYLE-A02']:
 hold.get('allowed_trial_jobs',{}).pop(name,None)
 if name not in hold.setdefault('completed_trial_jobs',[]):hold['completed_trial_jobs'].append(name)
hold['note']='R009兩次雙靴試驗完成，投影未過；本輪不再生成。其他新工作須有自己的已審查輸入，不需要額外使用者許可。'
update(holdpath,json.dumps(hold,ensure_ascii=False,indent=2)+'\n')
events=p/'evolution.jsonl';records=[json.loads(l) for l in events.read_text(encoding='utf-8').splitlines() if l.strip()]
if not any(v['event_id']=='EV-027' for v in records):
 event={'event_id':'EV-027','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'SINGLE_FRAME_CLEAN_EXPORT_AND_BOUNDED_BOOT_REPAIR','round':'R009','feedback':['FB-049','FB-050'],'method_version':'0.15','image_calls':2,'raw_returned':2,'ready_candidates':0,'motion_owner_positive_scope':'CURRENT_NW_F05_ONLY','boot_projection_results':['FAIL','FAIL'],'guide_raster_inputs':[0,0],'replay_RGBA_diff':[0,0],'outside_foot_ROI_diff':[0,0],'next_scope':'NW8thenremaining7directions;64logicalcells','record':'SINGLE_FRAME_WALKTHROUGH.md'}
 with events.open('a',encoding='utf-8') as f:f.write(json.dumps(event,ensure_ascii=False)+'\n')
print('Current method0.15 / plan0.11; trials labelled FAIL, hold allowances consumed; EV-027 recorded.')
