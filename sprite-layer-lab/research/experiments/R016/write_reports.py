from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,copy
from PIL import Image
r=Path(__file__).resolve().parent;p=r.parents[2]
read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def write(f,text):
 if f.exists():
  hist=r/'history'/('before-reports-'+f.stem+'-'+sha(f)+f.suffix);hist.parent.mkdir(exist_ok=True)
  if not hist.exists():hist.write_bytes(f.read_bytes())
 f.write_text(text,encoding='utf-8')
def put(f,obj):write(f,json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
v='R016-V002';mechanical=read(r/'checks/selected-set-A02/replay-locality-export.json');browser=read(r/'checks/browser-all-A02/report.json');qc=read(r/'checks/heuristics-A02/report.json');assert browser['status']=='PASS' and len(mechanical['rows'])==64
calls=[]
for f in sorted((r/'attempts').glob('*/execution.json')):
 ex=read(f);job=f.parent;im=Image.open(job/'raw.png');calls.append({'attempt':job.name,'execution':ex,'raw_present_at_final':True,'initial_delivery_success':ex['raw_exists'],'recovered_exact_delivery':(job/'delivery-amendment.json').exists(),'raw_sha256':sha(job/'raw.png'),'raw_size':list(im.size),'raw_alpha_extrema':list(im.getchannel('A').getextrema()),'backing_image_model':None})
assert len(calls)==7
flags={x['name']:len(x['flag_lines']) for x in qc['results']}
assert flags['edge-clip']==flags['stray-fragment']==flags['matte-residue']==0
checks={'status':'FLAGS_RETAINED_WITH_DISPOSITION','flag_counts':flags,'edge_fringe_disposition':'56/56unique continue REVIEW;actual light/dark/teal views examined by root/Astra. Neutral silver ink AA and inherited fringe are not removed just to pass a heuristic.','initial_stray_flags':2,'final_stray_flags':0,'source_cleanup':'checks/NW-new-stray-cleanup.json','not_rerun':'R015 generic bbox-anchor and region-fill historical findings are retained, not counted as fresh R016 tests.','anatomy':'Only shoulder join/order reviewed here;old finger/shoe limitations not recertified.'};put(r/'checks/heuristics-A02/DISPOSITION.json',checks)
issues=[('OWNER_JOIN_ORDER','user','sixdirections','IMPROVED_TRIAL_NOT_OWNER_ACCEPTED'),('RECTANGULAR_SOCKET_GUIDE','Astra','fiveunsubmittedguides','REFINED_BEFORE_CALL'),('NW_MISSING_GRAY_SEED','program','prepareNW','UNOBSERVED_NOT_INVENTED'),('S_OUTER_CLOTH_LEDGE','root/Astra','S/F02','SMALL_POINT_REMAINS_REVIEW'),('BODY_CLEANUP_HOLES','root/Astra','S/SE/NE','CLOSED_SELECTED_VERSIONS'),('N_CHROMA_EDGE','Astra','N/F04/F05','SOURCE_RGB_FIXED_ALPHA_KEPT'),('NE_WRONG_SHOULDER','root/Astra','NE/A01','A01_REJECTED_A02_USED'),('E_MASK_TRUNCATION','Astra','E/F03','FULL_SOURCE_CURVE_RESTORED'),('E_UPPER_BACK_HOLES','Astra','E/F01/F04/F07','CLOSED'),('NW_WRONG_DELIVERY_PATH','program','NW/A01','EXACT_ARTIFACT_RECOVERY_NO_REGEN'),('NW_SMALL_LAYER_ASSUMPTION','program','NW/V001','PASTE_XY_RESPECTED_IN_V002_PLUS'),('NW_DOUBLE_AND_NECK_THIRD_CAP','Astra','NW/V002','ACTUAL_ART_ANCHOR_AND_OCCLUSION_FIXED'),('NEW_CAP_SPECKS','program','NW/F05/F06','13PIX_PERFRAME_CLEARED_MAIN_UNCHANGED'),('EDGE_AND_DOUBLE_RIM_STYLE','Astra','NE/NW','REVIEW_RETAINED')]
ledger={'unit':'Issue groups;not independent frame failures or image-call failures','issues':[{'id':f'I{i:02}','code':code,'found_by':by,'scope':scope,'status':state} for i,(code,by,scope,state) in enumerate(issues,1)],'owner_original_messages':2,'owner_issue_groups':1,'new_owner_acceptance':0,'agent_visual_issue_groups':sum(by in ['Astra','root/Astra'] for _,by,_,_ in issues),'program_detected_issue_groups':sum(by=='program' for _,by,_,_ in issues)};put(r/'reviews/issue-ledger.json',ledger)
stats={'actual_image_calls':7,'initial_calls':6,'bounded_repair_calls':1,'exact_image_artifacts_returned':7,'provider_no_image':0,'initial_worker_raw_delivery_success':6,'initial_worker_raw_delivery_failure':1,'recovered_delivery_without_new_call':1,'source_calls_used_in_selected_art':6,'source_calls_not_selected':1,'generated_phase_source_cells':49,'used_phase_source_cells':42,'selected_logical_frames':64,'repaired_logical_frames':48,'W_SW_retained_bytes_identical':16,'selected_unique_PNG':56,'elapsed_call_seconds_sum':sum(c['execution']['elapsed_seconds'] for c in calls),'provider_price_or_cost':None,'backing_image_model':None,'requested_orchestrator':'gpt-6-luna','owner_accepted_clips':0,'machine_flag_counts_final':flags,'program_detected_issue_groups':ledger['program_detected_issue_groups'],'agent_visual_issue_groups':ledger['agent_visual_issue_groups'],'owner_original_messages':2,'owner_issue_groups':1,'calls':calls};put(r/'statistics.json',stats)
put(r/'outcome.json',{'id':'R016-OUTCOME-v1','status':'TRIAL_COMPLETE_ART_REVIEW','version':v,'action':'atk01','method_used':'0.16','recipe_promoted':False,'logical_frames':64,'repaired_frames':48,'W_SW_retained_frames':16,'actual_image_calls':7,'returned_exact_images':7,'provider_no_image':0,'delivery_recovery_incidents':1,'mechanical':'64_EXACT_RGBA_REPLAYS_SCOPE_LOCALITY_AND_ATLAS_PASS','guide_raster_reads':0,'browser':'PASS_64_HASHES_724_INSPECTIONS_8DIRECTIONS_2CYCLES','art':'REVIEW_NE_DOUBLE_RIM_NW_EDGE_STYLE_S_SMALL_POINT_SE_CLOTH','owner_acceptance':'NOT_REVIEWED','source_bundle_status':'LOCAL_READY_FOR_C001','Skill_modified':False,'Skill_exported':False})
total_inspections=sum(x['inspectionsDecoded'] for x in browser['directions'].values())
outcome=read(r/'outcome.json');outcome['browser_inspections_decoded']=total_inspections;outcome['browser']='PASS_64_HASHES_'+str(total_inspections)+'_INSPECTIONS_8DIRECTIONS_2CYCLES';put(r/'outcome.json',outcome)
write(r/'STATISTICS.md',f'''# R016 實際統計

文件ID：DOC-R016-STATS｜版本1｜2026-11-20｜維護root｜狀態TRIAL_COMPLETE／ART REVIEW｜使用者接受NOT_REVIEWED。

| 單位 | 實測 |
| --- | --- |
| 實際產圖呼叫 | 7＝六向初輪6＋NE定向修正1 |
| 工具回原圖／工具無圖 | 7／0；不等於美術7次成功 |
| 首次正確存檔／錯誤存檔 | 6／1；NW exact artifact恢復，不新增call |
| 最終採用來源call／未選 | 6／1；NE/A01錯側保留拒選 |
| 生成相位來源格／採用來源格 | 49／42；不是49次call |
| 最終整合 | 64 logical／56 unique PNG；六向48格修正，W/SW16格byte相同 |
| 呼叫耗時合計 | {stats['elapsed_call_seconds_sum']:.1f}秒；費用未公開，不換算費用 |
| 程式發現議題 | {ledger['program_detected_issue_groups']}個議題組；詳ledger，不把每次traceback當一張美術失敗 |
| root／Astra實圖發現 | {ledger['agent_visual_issue_groups']}個議題組；不冒充真人檢視 |
| 真人原話／缺陷組／正式接受 | 2則／1組／0；六向48格是製作範圍，不是48筆真人缺陷 |
| RGBA重播／mask外變更／正式guide讀取 | 64/64相同／0／0 |
| 原生4×2圖集／每向APNG | 8向裁格一致；745ms、固定1254畫布及pivot，F08精確複用F01 |
| 網頁 | 64格hash、{total_inspections}次對照圖decode，8向各實播兩輪，手機無溢出、JS錯誤0 |
| 初選游離碎片／最終 | 2格旗標／0；每格清13個新增像素、主輪廓RGBA0異動 |
| 最終裁邊／底色／fringe | {flags['edge-clip']}／{flags['matte-residue']}／{flags['edge-fringe']} unique旗標；fringe保留REVIEW |

[原始呼叫與分母](statistics.json) · [逐筆議題](reviews/issue-ledger.json) · [最終機械驗證](checks/selected-set-A02/replay-locality-export.json) · [機器原始旗標](checks/heuristics-A02/report.json) · [旗標判讀](checks/heuristics-A02/DISPOSITION.json) · [網頁驗證](checks/browser-all-A02/report.json)。

NE/A02雖RGBA，原alpha僅1..254且帶白陰影，未符合完全透明要求；保留raw與隔離步驟，不當作原圖透明合規。最後PNG由新透明畫布輸出。底層image model未公開；gpt-6-luna是請求的協作模型。圖像來源採用與使用者接受分開，不能報「7/7美術正確」。
''')
write(r/'ASSESSMENT.md','''# R016 方法評估與保留限制

文件ID：DOC-R016-ASSESS｜版本1｜2026-11-20｜維護root｜審查同一Astra｜狀態ART REVIEW｜接受使用者。

六向已使用獨立肩甲蓋住近端袖根，W/SW保留原PNG；改善的是肩臂接合及金屬／袖子疊序，不宣告64格所有人體細節正確。

| 步驟 | 證據支持的改善 | 不足／適用界線 |
| --- | --- | --- |
| 固定裁窗＋完整source | 可單獨位移甲片，保留遮住的部分，不重畫整人或縮手／劍 | 模型仍能在crop內畫錯位置、錯側或放大；NE/A01證明不能只信prompt |
| 拆金屬與袖座 | 明確使新金屬在近端袖根之上，袖座在袖子下 | 所有相機不能共用一張固定前後遮罩；髮、頸、胸需要保護 |
| 清舊甲與真實衣料補接 | S/SE胸側接回、E外弧與小洞恢復 | 過度依3D support清理，會挖掉上背或留下尖布；失敗版本全保留 |
| NE孤立RIGHT參考 | 排除另一側肩甲誘導，A02方向改善 | A02仍放大且帶白陰影，需要實際墨線隔離和共同尺度；這是組合改法，不能把成功單獨歸因某個詞 |
| 實圖肩位登錄＋原BODY遮擋 | NE不再挖胸，NW不再浮雙遠甲或壓後頸第三甲 | 3D是姿勢與長度基準，不能強吸已有繪圖偏差的甲面；遠肩未見部分仍UNKNOWN |
| 程式重播與區外RGBA | 可確認W/SW沒變、其他部位與地面基準沒被肩甲修圖帶動 | 配方能精確重播錯誤畫面；機械PASS不是美術PASS |
| checker＋Astra實圖 | 機器找到新增微碎片；Astra找到錯側、截直、缺口與第三甲 | fringe仍56/56unique，實看後保留REVIEW；真實使用者接受仍0 |

NE-V004在F01–F04/F07放大有雙道銀邊，部分上緣小凹；NW-V004沿用NW003的局部墨線不足／淺色階梯，僅清了13px新碎片，未假稱已重新繪好外墨線。S/F02仍有小尖布角，SE胸側深色斑及甲體厚度仍REVIEW。[選版v2](contracts/selected-directions-v2.json)、[NE審查](reviews/ASTRA-NE004-actual.md)、[NW審查](reviews/ASTRA-NW003-actual.md)保存細節。

R015原手指、鞋別、個別落足／收回殘差仍保留，不以本輪肩甲檢查重新認證。沒有單視圖唯一重建隱藏骨長、沒有改動METHOD0.16、沒有修改或匯出Skill。完整資料可供後續逐步討論；這輪不是方法普遍成功率或Skill因果收益證明。
''')
write(r/'00_README.md','''# R016：獨立肩甲覆袖根

文件ID：DOC-R016-ENTRY｜版本2｜2026-11-20｜維護root｜審查同一Astra｜狀態TRIAL_COMPLETE／ART REVIEW｜使用者接受NOT_REVIEWED。

[開啟R016-V002統一網頁](http://127.0.0.1:8765/viewer/#version=R016-V002&direction=NE&frame=2&inspection=final)：八方向各八格，六向肩甲修正，W/SW原PNG保留。逐格、連播、正式圖層、完整新甲／袖座、修正前、mask、線稿／色塊與3D仍在同一頁。

[逐步流程與演化](WORKFLOW.md) · [統計](STATISTICS.md) · [改善與不足](ASSESSMENT.md) · [來源選版v2](contracts/selected-directions-v2.json) · [64格manifest](composites/R016-V002/all-frames-manifest.json) · [原生圖集](exports/R016-V002/atlas.json) · [C001封存清單](checkpoints/C001/inventory.json)。

7次實際呼叫、7份exact原圖，含NE錯側拒選、NW錯路徑交付恢復、全部合成失敗與中間source／mask／定位。NE雙銀邊、NW墨線等仍REVIEW，不宣稱全美術正確。底層影像模型未公開；Skill尚未修改或匯出。後續回饋應開新輪引用本輪來源，不覆寫已封存結果。
''')
write(p/'00_START_HERE.md','''# 八方向劍士分層精靈圖實驗

文件ID：DOC-ENTRY｜版本0.16｜2026-11-20｜維護root｜狀態atk01肩甲修正試作完成／正式接受0｜美術接受使用者。

[開啟R016-V002統一網頁](http://127.0.0.1:8765/viewer/#version=R016-V002&direction=NE&frame=2&inspection=final)：六向加獨立肩甲覆袖根，W/SW16格byte保留；共64格，可逐格／連播，查看修正前、完整source、正式圖層、mask、線稿／色塊與3D。

[詳細流程與每次演化](evidence/experiments/R016/WORKFLOW.md) · [統計](evidence/experiments/R016/STATISTICS.md) · [改善與不足](evidence/experiments/R016/ASSESSMENT.md) · [原生圖集](evidence/experiments/R016/exports/R016-V002/atlas.json) · [文件治理](GOVERNANCE.md) · [全部流程HTML](http://127.0.0.1:8765/viewer/?view=workflow)。

64格重播與局部範圍、圖集／APNG、網頁已驗證。NE雙銀邊、NW墨線與既有R015其他解剖限制仍REVIEW；不以代理審查代替使用者接受。原圖、prompt、失敗、圖層與討論全保留。METHOD仍0.16，Skill未修改／未匯出。idle、move、dash、atk02/03、cast、hurt仍依[ACTION_PRODUCTION_PLAN](ACTION_PRODUCTION_PLAN.md)後續安排。
''')
ready=read(p/'review-readiness.json');ready.update({'current_version':v,'status':'ART_REVIEW','review_ready':False,'owner_acceptance':'NOT_REVIEWED','record':'evidence/experiments/R016/outcome.json','shoulder_repair_scope':['N','NE','E','SE','S','NW'],'known_style_review':['NE_DOUBLE_RIM','NW_EDGE_STYLE','S_F02_SMALL_POINT','SE_CLOTH']});put(p/'review-readiness.json',ready)
for name in ['ACTION_PRODUCTION_PLAN.md','EXPERIMENT_PLAN.md','GOVERNANCE.md']:
 file=p/name;text=file.read_text(encoding='utf-8')
 if '## R016 肩甲接合補記' not in text:write(file,text+'\n## R016 肩甲接合補記\n\nR016-V002完成六向48格獨立肩甲覆袖根試作；W/SW16格原PNG保留。METHOD仍0.16，NE/NW等畫風殘差保留REVIEW，使用者接受0。來源、失敗、逐步變更與統計以[R016流程](evidence/experiments/R016/WORKFLOW.md)及[outcome](evidence/experiments/R016/outcome.json)為準，不覆寫R015已封存資料；本輪未修改或匯出Skill。\n')
print(json.dumps({'reports_written':True,'actual_calls':7,'inspections':total_inspections,'program_issue_groups':ledger['program_detected_issue_groups'],'agent_issue_groups':ledger['agent_visual_issue_groups']}))
