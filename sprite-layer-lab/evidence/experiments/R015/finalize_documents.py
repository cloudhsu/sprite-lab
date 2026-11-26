from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();read=lambda f:json.loads(f.read_text(encoding='utf-8'));now=lambda:datetime.now(timezone.utc).isoformat()
def preserve(f):
 if f.exists():
  dest=r/'history'/('before-final-'+f.stem+'-'+sha(f)+f.suffix);dest.parent.mkdir(exist_ok=True);dest.write_bytes(f.read_bytes())
status=read(r/'checks/current-production-status.json');assert status['completed_calls']==18 and status['raw_returned_calls']==18 and status['running_calls']==0;browser=read(r/'checks/browser-all-A02/report.json');assert browser['status']=='PASS';mechanical=read(r/'checks/selected-set-A01/replay-and-atlas.json');assert mechanical['logical_frames']==64
outcome={'id':'R015-OUTCOME-v1','status':'TRIAL_COMPLETE_ART_REVIEW','version':'R015-V001','action':'atk01','logical_frames':64,'new_frames':56,'retained_NW_frames':8,'unique_final_hashes':56,'new_unique_final_hashes':49,'actual_image_invocations':18,'returned_raw_calls':18,'no_image_calls':0,'initial_calls':14,'directed_repair_calls':4,'generated_phase_source_cells':101,'actual_call_seconds_sum':status['elapsed_call_seconds_sum'],'backing_image_model':None,'requested_luna_orchestrator':'gpt-6-luna','same_Luna_and_Astra_sessions':True,'method_used':'0.16','method_recipe_promoted':False,'art_review':'REVIEW','owner_acceptance':'NOT_REVIEWED','accepted_complete_directions':0,'Skill_modified':False,'exported_to_Skill':False,'source_bundle_status':'LOCAL_READY_FOR_C001','cutoff':'evidence/experiments/R015/checkpoints/C001/inventory.json'};(r/'outcome.json').write_text(json.dumps(outcome,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
issues=[
 ('I01','BODY_SCALE','all7','FAIL_ORIGINAL_LAYOUT_IMPROVED_WITH_SHARED_SCALE','BODY七向首輪偏大；各向六格共用尺度及整層平移，不逐骨fit'),
 ('I02','LOW_ALPHA_HAZE','multiple','CLEANED_DERIVED_MASKS_RETAINED','原圖霧光保留，派生只移除強輪廓4px外alpha<64'),
 ('I03','MAGENTA_EDGE','RIGHT_sources','IMPROVED_REVIEW','同部件4px來源RGB補色，alpha不變；薄邊仍REVIEW'),
 ('I04','BINARY_MASK_BREAK','SE F01/F04/F06/F08','IMPROVED','最近表面Z取代proxy二元前後外推，刃與護臂連續'),
 ('I05','PAULDRON_JOIN','SE/NE/E','IMPROVED_WITH_RESIDUALS','部分ROI直切產生階梯，改真銀甲曲線；E/F04/F07亮邊仍在'),
 ('I06','WRONG_VIEW','N F05/F06','REPLACED','NW式側弓步換正北深度步；單張原圖1254非要求1024'),
 ('I07','BLADE_PROJECTION','N sevenframes','IMPROVED_NOT_EXACT','另明列投影端點；尖誤差約8..31降到2..7nativepx，非骨架真值'),
 ('I08','EARLY_RECOVERY','N F07','REVIEW','前後腳深度收回較早，NW回收也保留既有殘差'),
 ('I09','DETACHED_PURPLE_LINE','N F06 repair','REMOVED_VERIFIED_COMPONENT','32core/50含AA像素；主體0刪除，區外0'),
 ('I10','MISSING_SHOULDER_LIFT','S F02/F03','F03_IMPROVED_SEAM_REVIEW','新局部來源整片定位抬肩；F03有限補2pixel，色線小缺口仍REVIEW'),
 ('I11','RAISED_FAR_ELBOW','SW F07','REPLACED_WITH_RESIDUAL','F01整臂位移殘差25px先拒絕；新source低肘，外袖偏厚'),
 ('I12','LEAD_FOOT_OFFSET','SW F05/F06','REVIEW','前靴比guide向左約26、向上6nativepx，後靴符合'),
 ('I13','LOW_BLADE_TIPS','E F01/F07','REVIEW','尖y較guide低約11/16nativepx，未據此斷言穿地'),
 ('I14','EXPOSED_BLADE_EDGE','W F07','REVIEW','腿間露刃較guide寬，遠肘本向合理'),
 ('I15','PROVENANCE_UUID_TYPO','W RIGHT response','VERIFIED_AMENDMENT','raw_source3b62誤寫，exact_call_artifact與copy/hash事件為4b62；原回覆不改')]
(r/'reviews/issue-ledger.json').write_text(json.dumps({'unit':'15 agent-visual/workflow issue groups,not15failedcalls;frameinstancesnotdeduplicatedintoaqualityrate','owner_new_findings':0,'issues':[{'id':i,'code':code,'scope':scope,'status':state,'detail':detail,'found_by':'root/Astra'} for i,code,scope,state,detail in issues]},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
preserve(r/'STATISTICS.md');md=['# R015 最終實驗統計','','文件狀態：TRIAL_COMPLETE／ART REVIEW｜日期2026-11-20','', '| 單位 | 實測 |','| --- | --- |','| 實際產圖呼叫 | 18＝14初輪＋4定向修正 |','| 有回原圖／無圖 | 18／0 |','| 原始相位來源格 | 101；不是101次call |','| 新方向 | 7向×8格＝56格／49unique PNG |','| 沿用NW | 8格／7unique PNG，不當本輪新產 |','| 最終整合 | 8向×8格＝64格／56unique PNG |',f'| 呼叫耗時合計 | {status["elapsed_call_seconds_sum"]:.1f}秒（非費用） |','| 機械重播與圖集 | 64/64 RGBA相同、正式讀導引0、8向APNG745ms |','| 瀏覽器 | 64格hash、436對照圖、8向各兩輪、手機不溢出 |','| 選版裁邊／碎片／底色 | 56unique各0旗標 |','| 選版邊緣 | 56/56unique有fringe旗標，保留REVIEW |','| 填色一致性 | 2向3格旗標；已逐格看圖並用獨立BODY白髮ROI複核，非缺平塗 |','| 通用bbox錨點 | 8/8方向旗標；pivot固定，不能當腳底／世界位移真值 |','| AI視覺／流程發現 | 15個議題組，見逐筆ledger；不等於15失敗call |','| 真人本輪新發現／正式接受 | 0／0，尚未收到本輪驗收 |','', '有回原圖是工具成功，美術接受仍NOT_REVIEWED；不計「18/18美術正確」。原圖全部保留；N錯向格與原投影、SE二元遮擋失敗、局部mask失敗、兩次瀏覽器檢查前置條件錯誤及未完成合成也都保留。','', '[實際呼叫與hash](checks/current-production-status.json) · [機械64格](checks/selected-set-A01/replay-and-atlas.json) · [機器旗標](checks/selected-set-A01/heuristic-report.json) · [填色／邊緣判讀](checks/selected-set-A01/QC-DISPOSITION.json) · [AI逐項發現](reviews/issue-ledger.json) · [瀏覽器](checks/browser-all-A02/report.json)']
(r/'STATISTICS.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
(r/'ASSESSMENT.md').write_text('''# R015 方法評估與剩餘限制

文件狀態：試產選版完成，使用者美術接受NOT_REVIEWED。METHOD仍0.16，未把這輪變成普遍成功規則。

| 步驟／變更 | 實際改善 | 不足／下輪可驗 |
| --- | --- | --- |
| 同一3D動作換七相機 | 八方向相位與相機有共同來源，不鏡射 | 不能保證AI保住肩、腳、掌與投影 |
| BODY6＋完整RIGHT7 | 保存遮住前的全臂／全刃，能獨立定位與重組 | BODY常自行放大；需原生觀測、整層登錄。手指證據不足 |
| 窄工作格固定crop | SE實測無系統橫壓，肩肘護手尖能回投 | 畫布尺寸正確仍可能局部改投影；N短刃需另修 |
| 洋紅bodycontext | 右臂尺度較isolated來源穩；身體RGB不進正式圖 | chroma spill需處理；去key不是解剖認證 |
| 最近表面Z | 避免SE膝／脛處刃心斷裂與髮切護臂 | AI形狀不等於3D面；肩甲需實圖曲線override |
| 全真銀甲曲線覆袖根 | 比部分ROI硬切連續，SE/NE/E已有實圖比較 | 規則不是任意角度的完整人體排序；S缺肩帶姿勢不能只修mask |
| 定向來源修正 | N正背步與投影改善，S抬肩、SW收肘改善 | 單張尺寸未照要求、局部定位仍要整片平移；S頸接縫等仍REVIEW |
| F01整臂剛性reuse預試 | 在產圖前以殘差25px拒絕不適合的SW F07替換 | 有一張合理來源不代表所有相位能靠位移得到 |
| 機器＋AI實圖分工 | 程式抓到來源UUID／alpha區外異動／連通碎片等；AI找到錯向與肩缺失 | bbox錨點、填色ROI會誤報；finger/鞋別不能由命名通過 |

每向選版與具體殘差見[選擇契約](contracts/selected-directions-v1.json)、[Astra最終複核](reviews/ASTRA-final-eight-directions.md)、[15議題ledger](reviews/issue-ledger.json)。手別／鞋楦證據不足一律UNKNOWN，不以右手字樣當解剖證明。

完整2D骨架重建與3D骨長獨立比對尚未執行；這輪做的是實圖代理點、整層變換與depth metadata，不宣稱線代能從單視圖唯一還原隱藏肢體。遊戲真正顯示尺寸、collision center及移動向量未提供；128/256/512為review顯示，root motion由runtime負責。底層影像模型未公開。

本輪保存整套提示詞、引用hash、原圖、失敗、圖層、mask、配方與討論演進，供後續討論／技能優化。沒有修改或匯出Skill；目前只是本機證據，不是成效因果證明或已接受release。
''',encoding='utf-8')
preserve(r/'00_README.md');(r/'00_README.md').write_text('''# R015：atk01 八方向試產整合

文件ID：DOC-R015-ENTRY｜版本1.2｜2026-11-20｜維護root｜審查同一Astra｜狀態TRIAL_COMPLETE／ART REVIEW｜使用者接受NOT_REVIEWED。

[統一網頁R015-V001](http://127.0.0.1:8765/viewer/#version=R015-V001&direction=SE&frame=0&inspection=final)：每向八格，可看逐格、連播、正式圖層、完整來源、色塊、線稿與3D。七個新方向56格；NW沿用R014-V007八格。每向745ms、F06身體沿F05、F08同F01。

[逐步流程與演進](WORKFLOW.md) · [統計](STATISTICS.md) · [方法評估](ASSESSMENT.md) · [選版契約](contracts/selected-directions-v1.json) · [最終Astra](reviews/ASTRA-final-eight-directions.md) · [64格manifest](composites/R015-V001/all-frames-manifest.json) · [原尺寸圖集輸出](exports/R015-V001/atlas.json) · [本機封存清單](checkpoints/C001/inventory.json)。

原圖18份、所有提示詞、mask與失敗版本均保留；有回圖不等於美術通過。手指／鞋別UNKNOWN及各向接縫／足距／回收等REVIEW見選版契約。Skill尚未修改或匯出。後續更正應開新輪並引用本C001，不覆寫封存。
''',encoding='utf-8')
for name in ['00_START_HERE.md','ACTION_PRODUCTION_PLAN.md','EXPERIMENT_PLAN.md','GOVERNANCE.md','review-readiness.json','action-catalog.json']:
 preserve(p/name)
(p/'00_START_HERE.md').write_text('''# 八方向劍士分層精靈圖實驗

文件ID：DOC-ENTRY｜版本0.15｜2026-11-20｜狀態atk01八方向八格試作已齊／正式接受0｜維護root｜美術接受使用者。

[開啟R015-V001統一網頁](http://127.0.0.1:8765/viewer/#version=R015-V001&direction=SE&frame=0&inspection=final)：八方向各八格，逐格、連播、圖層、完整右臂來源、線稿／色塊與3D對照都在同一頁。七向新製56格，NW保留R014-V007八格；APNG每向745ms。

[逐步實驗流程](evidence/experiments/R015/WORKFLOW.md) · [統計](evidence/experiments/R015/STATISTICS.md) · [評估與已知問題](evidence/experiments/R015/ASSESSMENT.md) · [八向選版](evidence/experiments/R015/contracts/selected-directions-v1.json) · [原尺寸圖集](evidence/experiments/R015/exports/R015-V001/atlas.json) · [C001清單](evidence/experiments/R015/checkpoints/C001/inventory.json)。

可播放的試作仍ART REVIEW；部分手指／鞋別證據不足、肩頸接縫、足距和回收殘差保留，不宣稱全64格人體正確。真正接受由使用者實際回饋記錄。18次回圖、失敗與修正全保留；底層影像模型未公開，不從Luna名稱推測。

[製作進度](http://127.0.0.1:8765/viewer/?view=progress&action=atk01&direction=SE&run=R015) · [全部流程HTML](http://127.0.0.1:8765/viewer/?view=workflow) · [METHOD0.16](METHOD.md) · [文件治理](GOVERNANCE.md) · [後續動作規劃](ACTION_PRODUCTION_PLAN.md) · [動畫落點](ANIMATION_REVIEW.md) · [沿革](evolution.jsonl)。idle/move/dash/atk02/03/cast/hurt仍在後續規劃，本輪只補atk01方向。Skill未修改、未匯出本機證據包。
''',encoding='utf-8')
plan=p/'ACTION_PRODUCTION_PLAN.md';text=plan.read_text(encoding='utf-8').replace('版本：1.4','版本：1.5').replace('現在正式人物仍只有單格探索，沒有已完成的八方向動畫。','目前atk01八方向各8格試作R015-V001已齊，正式美術接受仍0；單格、來源與遮擋限制繼續留存。').replace('每方向8格；單格流程已驗，完整方向0','每方向8格；8方向試作已齊，正式接受0');text+='\n\n## 2026-11-20 R015 八向試產狀態\n\n使用者「那剩下方向也做一做」後，七向新製56格，NW沿R014-V007，整合R015-V001共64格；選版／瑕疵與完整紀錄見[R015](evidence/experiments/R015/00_README.md)。18calls全部回圖，這是試產完成，不是8方向美術驗收。後續idle、move、dash、atk02/03、cast、hurt仍PLANNED。\n';plan.write_text(text,encoding='utf-8')
for name,extra in [('EXPERIMENT_PLAN.md','R015完成七向新來源、逐向遮擋與定向修正的試產；原始14calls加4有界repair＝18raw，整合64格，METHOD0.16未普遍升格。'),('GOVERNANCE.md','R015以選版契約、逐次raw/inputs/prompt/hash、workflow-events、source/mask/配方、技術旗標與AI/owner分帳，完成後C001封存。W來源UUID誤植以同次copy/hashamendment補證，原回覆不改。S/初次SW工具未完成版保留且不算成品。下一輪只能追加amendment，不覆寫本輪。')]:
 file=p/name;file.write_text(file.read_text(encoding='utf-8')+'\n\n## R015 製作補記\n\n'+extra+'詳見[R015流程](evidence/experiments/R015/WORKFLOW.md)。\n',encoding='utf-8')
ready=read(p/'review-readiness.json');ready.update({'status':'ART_REVIEW','ready_count':0,'prototype_directions':8,'message':'atk01八方向各8格試作已齊；自檢與已知問題有紀錄，手指／鞋別與部分接縫仍REVIEW/UNKNOWN。','record':'evidence/experiments/R015/ASSESSMENT.md'});(p/'review-readiness.json').write_text(json.dumps(ready,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');cat=read(p/'action-catalog.json')
for action in cat['actions']:
 if action['id']=='atk01':action['trial_production']={'version':'R015-V001','directions_with_eight_frames':8,'owner_accepted_directions':0,'source':'evidence/experiments/R015/outcome.json'}
(p/'action-catalog.json').write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
hp=p/'runtime/generation-hold.json';preserve(hp);hold=read(hp);names=[v['attempt'] for v in status['calls']]
for name in names:hold['allowed_trial_jobs'].pop(name,None)
hold['completed_trial_jobs']=list(dict.fromkeys(hold.get('completed_trial_jobs',[])+names));hold['note']='R01518executed/18raw/0noimage;allR015allowancesclosed. No automatic retries. Later bounded trial may receive fresh reviewed hash proof without additional user permission.';hp.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Finaldocumentswritten;18raw/64frames,artREVIEW,holdallowancesclosed.')
