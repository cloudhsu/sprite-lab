"""Truthful NW8 handoff records from actual calls, selected artifacts and checks."""
from pathlib import Path
from datetime import datetime,timezone
import copy,hashlib,json,sys
from PIL import Image
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'))
from record_workflow_step import record_event
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();read=lambda f:json.loads(f.read_text(encoding='utf-8'));rel=lambda f:f.relative_to(p).as_posix()
now=lambda:datetime.now(timezone.utc).isoformat()
def put(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:
  if isinstance(v,str):out.write(v)
  else:json.dump(v,out,ensure_ascii=False,indent=2);out.write('\n')
def preserve(f):
 target=r/'history'/('before-final-'+f.stem+'-'+sha(f)+f.suffix)
 if not target.exists():target.write_bytes(f.read_bytes())

version='R014-V007';sequence=read(r/f'composites/{version}/sequence.json');selected=read(r/'checks/selected-V007-A01/report.json');browser=read(r/'checks/browser-NW-eight-A03.json')
assert browser['status']=='PASS' and selected['pivots_equal'] and selected['F08_F01_exact_hash_equal']
calls=[]
for job in sorted((r/'attempts').iterdir()):
 if not(job/'execution.json').exists():continue
 execution=read(job/'execution.json');row={'attempt':job.name,'execution':execution,'prompt_sha256':sha(job/'prompt.txt'),'inputs_sha256':sha(job/'inputs.json'),
  'raw_returned':(job/'raw.png').exists(),'backing_image_model':None}
 response=read(job/'response.txt');row['backing_image_model']=response.get('exact_backing_image_model_if_exposed')
 authored=(job/'prompt.txt').read_text(encoding='utf-8');reported=response.get('actual_submitted_prompt')
 row['reported_prompt_exact_match']=reported==authored;row['reported_prompt_equal_ignoring_final_newlines']=isinstance(reported,str) and reported.rstrip('\r\n')==authored.rstrip('\r\n')
 if row['raw_returned']:
  row.update({'raw_sha256':sha(job/'raw.png'),'source_path':response['raw_source'],'exact_source_hash_match':sha(job/'raw.png')==sha(Path(response['raw_source'])),'dimensions':list(Image.open(job/'raw.png').size)})
  assert row['exact_source_hash_match']
 else:row['failure']='IMAGE_TOOL_INPUT_MODERATION_VIOLENCE_NO_ARTIFACT_NO_RETRY'
 calls.append(row)
assert len(calls)==6 and sum(v['raw_returned'] for v in calls)==5
put(r/'checks/final-call-provenance.json',{'id':'R014-CALLS-v1','calls':calls,'requested_calls':6,'raw_returned':5,'no_image':1,
 'orchestration_model_requested':'gpt-6-luna','same_persistent_session':'01a1ec7e-b958-7c41-a61c-63f19eba1669','image_tool':'image_gen__imagegen','backing_image_model':None,
 'source_call_identity_limit':'Exacttoolreturnedartifactpathsandhashesretained;providerdidnotexposebackingimage model/exacttoolcallIDinallresponses.'})
put(r/'inputs/owner-request.json',{'request':'把整個NW做完吧','received_date_local':'2026-11-20','timezone':'Asia/Taipei','scope':'Currentatk01NW8phases;nototheractions/directions','new_art_acceptance':False})

review='''# R014最終視覺複核：八格成立，整段REVIEW

文件ID：DOC-R014-ART-REVIEW｜版本：1｜日期：2026-11-20｜審查：沿用同一Astra｜維護：root｜接受：使用者尚未審圖

Astra實看原生8張、深淺底與配方並逐格解碼APNG。八格能讀出站姿→抬肘→過頭→前踏→主斬→下方隨揮→回收→原站姿。F03停140ms、F04/05各65ms能形成蓄力及短斬。F08/F01 PNG相同，APNG實讀90/90/140/65/65/95/110/90ms，總745ms。

| 格 | 實際來源／可讀內容 | 未解／判讀界線 |
| --- | --- | --- |
| F01 | 放鬆站姿，低垂刃尖從腿側露出；F08共用 | 握拳與空手拇指根遮住，手別UNKNOWN；V007已解游離灰點，肩袖在y539→540留5px小台階，512播放不突出 |
| F02 | 抬肘蓄力，空手高解析支持LEFT，腕口連續 | 新RIGHT握手的獨立拇指根/虎口不足，UNKNOWN |
| F03 | 握點越頭、與F02不同，空手自然屈指 | 空手指根重疊，LEFT手別UNKNOWN；RIGHT同樣UNKNOWN，柄尾藏於拳腕 |
| F04 | 前膝抬起、鞋尖上揚、頭頂啟斬；LEFT有支持 | 右手細節UNKNOWN，鞋楦在原生小尺寸配對證據有限 |
| F05 | 原R013-V003逐byte保留，主斬／弓步／LEFT來源與雙靴修補 | 原BODY布局FAIL/後見校準、刃柄軸REVIEW、靴投影與小材質痕全部保留，不新增使用者接受 |
| F06 | F05 BODY/LEFT/雙靴hold95ms，RIGHT繼續向下；V006肩帽突塊已閉合 | 護手貼近空手護臂，縮小後手界變弱；RIGHT手別UNKNOWN；原guide微小BODY lean變化省略 |
| F07 | 重心回收，右肘往身後，袖腕連接 | 回收較急，前靴圖像代理相鄰位移約(68,32)1254px，非真骨點；兩手局部被遮UNKNOWN |
| F08 | 與F01相同，循環無接點差 | 沿用F01所有已知細節 |

F06局部肩口以BODY本身的髮／領／銀甲邊界恢復，ROI全RGBA與BODY-alone差0，Astra複核無新接縫。F01最後只在[666,523,681,540)恢復BODY肩緣，V006兩個鋸點／游離灰片已解；小台階照留，不宣稱全肩完美。

去紫固定原mask282點中，240點借同材質鄰近原生RGB、原alpha不變；42點在刀刃、袖緣、護手與手邊，Astra逐點確認不能當背景統刪，全部保留原alpha。六個完整RIGHT來源有保存，但形態手別、完整柄尾／武器款式共軸不足，尚未正式驗收。第5call近景被工具拒絕且無圖，不曾重送。AI審查不是人類使用者接受。
'''
put(r/'reviews/ASTRA-final-NW-eight.md',review)

statistics=f'''# R014 NW八格的實際統計

文件ID：DOC-R014-STATISTICS｜版本：1｜日期：2026-11-20｜維護：root｜範圍：atk01/NW八個邏輯相位

| 類別 | 實際數值 | 分母／限制 |
| --- | --- | --- |
| 產圖工具 | 6次已執行呼叫，5張raw回圖，1次無圖 | 無圖是RIGHT近景input moderation violence，錯誤原文及request ID保留，未重送；不是6張成品 |
| 工具回圖率 | 5/6（83.3%） | 只代表有PNG，不代表人體或美術成功 |
| 生成耗時 | {sum(v['execution']['elapsed_seconds'] for v in calls):.3f}秒 | 逐job elapsed相加，非總人工作業時長；實際費用未公開，留null |
| 最終邏輯格 | 8格，7份唯一最終PNG | F08明確重用F01；F05保留R013；新六相位並非六次獨立呼叫 |
| 合成演化 | V001至V007共7修訂 | 同一8格情境的修訂，不能灌成56個成功格 |
| 原分層初輪 | RIGHT atlas六格比例／肘形／肩甲FAIL | 零通過初輪RIGHT來源；BODY3格手別UNKNOWN。不是完整分層方法的一般失敗率 |
| 上下文介入 | FULL一次、keyedRIGHT一次，後者接近guide且保留完整來源 | FULL的待機遮擋與F06跨距不合，未直接當最終；LEFT細節另回圖一次 |
| 局部來源copy | 240/282殘紫點作RGB來源回貼，42點保留 | 未改輪廓alpha，未把刀身真邊緣當背景剃掉 |
| 原始／程式QC | technical-A01：29唯一raw/歷史合成，edge1、stray7、matte0、fringe28有旗標 | 這個截止只含當時V001–V004，不與最後8格混分母 |
| 最後8格QC | edge-clip0/8、stray0/8、matte0/8、region-fill0/8旗標；edge-fringe8/8旗標保留 | 7唯一PNG、8曝光，非全部程式檢查全過 |
| anchor-drift | 5/8被通用圖像底部代理旗標 | 前踏/抬腳/弓步改變可見底部重心；原數值不清掉，不以此推真骨盆；與固定pivot分項 |
| 地面／定位 | 後右鞋heel/sole圖像代理X/Y對F05差0；8格ground-proxy全395/395 | 該代理曾用於登錄，屬重測不是獨立解剖證明。世界原點投影不是所有腳同一Y |
| sequence-qc | 8/8有內容、edge_touch0，scaleCV=.0423，heightCV=.1938 | 未給限制的原工具只報數字，不把exit0當品質PASS；phase變化保留 |
| 原生逐格AI審查 | 同一Astra檢視8格與連續相位 | 非盲測，人類新圖審閱尚未進行；RIGHT6新姿勢手別UNKNOWN不列成功 |
| 人類使用者檢查 | 新R014審閱0格；缺陷數未測 | 不填0個人工缺陷；FB-057舊鞋否決留在R012，不移成新圖的已接受 |
| 動畫時長 | HTML/APNG宣告745ms，APNG逐格實讀總745ms | GIF格式10ms量化，不能把GIF說成精準745ms |
| 網頁實測 | 8張正式hash、44檢視圖、43來源連結、手機版無水平溢出、JS錯誤0 | 實際播放18次相位轉換，排程改良後兩循環750.3/747.5ms；非遊戲引擎效能 |
| 正式接受 | 0段使用者驗收完成 | 製作與可播放已完成，整段美術維持REVIEW |

[全部call來源與prompt比對](checks/final-call-provenance.json) · [歷史QC原始輸出](checks/technical-A01/report.json) · [最後8格QC](checks/selected-V007-A01/report.json) · [瀏覽器實測](checks/browser-NW-eight-A03.json)。底層影像模型未公開；Luna是請求的執行代理，不能當影像模型名。本輪多因素逐步修復，沒有受控A/B因果比較或8方向成功率。
'''
put(r/'STATISTICS.md',statistics)
put(r/'ASSESSMENT.md','''# R014哪一步改善、哪一步仍不足

文件ID：DOC-R014-ASSESSMENT｜版本：1｜日期：2026-11-20｜維護：root｜分類：本機試產，不是Skill一般收益證據

| 步驟 | 實測改善 | 不足／下一步 |
| --- | --- | --- |
| 共享8相位及固定格圖集 | 由單格走到可讀的完整揮砍；F08重用使首尾同圖 | 只NW；其他7向、idle/move/dash/atk02/03/cast/hurt都未生成 |
| 獨立BODY/RIGHT | 來源可拆驗、保留完整隱藏臂劍 | 孤立RIGHT被放大1.71–2.53倍並改肘/加肩甲；原位V001 FAIL，不能縮骨硬救 |
| FULL上下文 | 完整人物約束讓比例和肩握點改善 | 仍改了待機遮擋，F06兩手接近與跨距偏大；未直接取代分層交付 |
| 洋紅BODY上下文＋完整RIGHT在前 | 同時保有整體尺度與未遮擋源，比孤肢容易核對；肩甲不再重複 | 單色去除不能唯一還原半透明邊緣，282殘紫點；六手原生太小，手別UNKNOWN |
| 高解析手源 | LEFT-F02/F04/F06的指甲/掌背/拇指根可判，局部貼回保持腕向 | F01/F03/F07因遮疊仍UNKNOWN；RIGHT近景被工具拒絕無圖。不能用放大舊圖當新增證據 |
| 常數尺度／整層登錄 | 六格新BODY用同一scale .8631857661890189；肩袖代理只整層平移，不縮臂縮劍 | 原raw布局FAIL保留，heel代理被擬合不算獨立人體證明；真關節、完整2D→3D骨長反推未測 |
| F06 bodyhold | 保留F05已踩穩的腳、正確LEFT與修靴，只讓新RIGHT下揮；前足不再滑走 | 省略原微小軀幹lean；護手靠左護臂，回收至F07仍急，後續可加曝光/相位但本輪沒有偷改8格時間 |
| 真實輪廓遮擋修補 | F06袖帽突塊閉合，F01游離灰點清除，完整來源不改，區外RGBA0 | F01肩緣還有5px小台階；42個真部件邊的紫污染不刪，fringe旗標保留 |
| 純2D新透明畫布 | 最後逐格只讀正式AI來源，0guide raster，重播一致；圖層/遮罩/座標保留 | 純淨來源與可重播不等於解剖正確或美術接受 |
| 連播／Web實測 | 真實8格與745ms APNG、sourcehash/連結/手機版皆驗證；deadline排程減少累積延遲 | 實際遊戲尺寸/引擎位移/碰撞中心未提供；縮小可讀性與完整鞋別未達正式接受 |
| 紀錄時效 | attempt request/events/execution完成時自動留UTC；每版/每步留原始與失敗 | 部分canonical stage摘要在整合時才追加，時間如實保留；後續可把原始call完成自動映射stage，減少看板延遲 |

本輪沒有修改Skill，也沒有匯出或採用Skill證據包。完整專案與本輪來源先保存在本機；後續優化須保留來源crosswalk與雜湊，另依既有developing-eval格式選取／受檢，不把本案試產當一般正確率。
''')
put(r/'checks/execution-incidents.md','''# R014執行／工具問題記錄

維護：root｜日期：2026-11-20｜範圍：本輪流程問題，與美術缺陷分開

- 初始兩個sandbox讀取因Windows CreateProcessAsUserW error5未啟動，改用已授權workspace的受檢執行；沒有圖片呼叫。
- preview_body.py初次缺少previews目錄而FileNotFoundError；建立目錄後重跑，原始PNG未改，非產圖失敗。
- 第一版只讀style-registration probe誤把前腳當後腳，髮ROI也混灰甲/刃。未套任何修正，原錯報告保留；改用既有connected-components擇髮塊及分開後鞋ROI，v2另存。
- RIGHT-HAND-DETAIL-A01唯一一次呼叫被image tool以input moderation/violence拒絕，request ID 04235324-8140-4761-a9a3-bc569019173f。執行代理exit0不代表有圖；raw不存在，response/stderr明載，沒有重送。序列佇列正確停止，LEFT獨立繼續原已審job。
- Browser A01 phase-ID regex在嵌套JS字串掉反斜線，測不到transition。修成[0-9]後A02實測18次轉換；不是把A01改PASS。
- A02暴露舊setTimeout相對排程會疊加DOM/繪圖成本，循環約820ms。保存舊app.js後改monotonic deadline，A03兩循環750.3/747.5ms；圖片hash未變。
- pivot exact比較在V006為false：新camera與舊F05尾數差3.92e-10px。V007採保留F05值作canonical，純metadata，不動任何像素。原報告不覆寫。
- V005較小肩口mask、V006肩口修好但F01有12px游離分量，V007依BODY自身輪廓清掉；各版與差異都保留。最後仍有小台階及真正部件殘紫，不標零瑕疵。
''')

preserve(r/'WORKFLOW.md');text=(r/'WORKFLOW.md').read_text(encoding='utf-8').replace('版本：1｜','版本：2｜',1).replace('狀態：IN_PROGRESS','狀態：八格試作已組合／整段REVIEW',1)
text+='''

## S07至S18：實際執行與成果

| 步驟 | 實際工作與輸出 | 改善／不足 |
| --- | --- | --- |
| S07 | 帶純洋紅BODY上下文、完整RIGHT在其前，實際回圖一次 | 肢體比例／舉肘改善，肩甲不混層；與BODY有清楚責任邊界 |
| S08 | 既有shared key_magenta(90,160)，保留raw/去色mask/每格來源；282殘紫點中240以同材質鄰近RGB回貼 | 原alpha不變，42點保留；不是用放寬閾值剃掉刀刃 |
| S09 | 高解析RIGHT近景無圖失敗；LEFT近景真回圖；原96crop→512detail→原位96逆映射 | 只採新舊skin輪廓union+2px；F06新LEFT不用；RIGHT證據缺口不隱藏 |
| S10 | 新BODY同scale .8631857661890189，依後鞋heel/sole圖像代理平移；RIGHT以實際袖根／遠肩甲代理整層平移 | 代理與真肩／真踝分開；原布局FAIL、前後差異與不確定度保留 |
| S11 | F06用F05 BODY+LEFT+靴+後脛修補來源保持95ms，新RIGHT隨揮 | 不再讓前腳滑走；原細小lean變化省略，作明確采樣修訂 |
| S12 | 本格Z分類擴到實際RIGHT輪廓，前後拆片；final重新建立透明畫布，只讀AI正式層 | 完整源、alpha可見mask、登錄座標與重播報告皆留；guide不是最終RGB |
| S13 | 依實際BODY肩緣遮掉F06錯露袖帽，F01游離點局部清除 | V005/6/7逐次留存，區外0；F01微台階、部件殘紫、握手近護臂保留REVIEW |
| S14 | 8個1254 PNG、4×2原尺寸圖集、512 review strip、GIF及精準APNG | F05原圖不變、F08=F01，7份unique PNG；APNG745ms，GIF有10ms量化 |
| S15 | 全8格跑原有edge/stray/matte/fringe/region-fill/sequence/anchor/grid/flat-cut/ground工具 | 非全過；fringe、anchor代理flag保留與相位解釋；後右鞋代理對參考差0不當骨架合格 |
| S16 | 真瀏覽器逐格、44檢視影像、43來源連結、8hash、F06新guide、手機版、真2循環 | 修排程後750.3/747.5ms；APNG精確745，非遊戲引擎效能保證 |
| S17 | 整合MD→同一HTML、逐步journal及immutable evidence snapshots | 部分stage摘要是整合時追加，實際call時間仍看execution，不回填假時間 |
| S18 | 本機校驗清單／checkpoint封存、演化事件；不修改Skill或匯出 | 保存不等於使用者接受；下一方向／其他動作仍未生成 |

### 本輪的最短回放路徑

[V007序列與來源](composites/R014-V007/sequence.json) · [八格淺底](previews/R014-V007/NW-contact-light.png) · [深底](previews/R014-V007/NW-contact-dark.png) · [精準APNG](previews/R014-V007/NW-cycle.apng) · [原尺寸圖集](composites/R014-V007/NW-spritesheet-4x2.png) · [統計](STATISTICS.md) · [步驟改善與不足](ASSESSMENT.md) · [最終Astra判讀](reviews/ASTRA-final-NW-eight.md) · [工具問題](checks/execution-incidents.md)。

未採用的FULL路徑V002、獨立層FAIL V001、未修手基準V003和後續V004/5/6均可在同一viewer選。所有attempt prompt/inputs/request/events/stderr/response/execution/raw、formal layers、mask、轉換與來源點都有保存。高解析RIGHT無圖不造raw占位。底層影像模型未公開。
''';(r/'WORKFLOW.md').write_text(text,encoding='utf-8')
preserve(r/'00_README.md');(r/'00_README.md').write_text('''# R014：NW atk01八格完整試作

文件ID：DOC-R014-ENTRY｜版本：2｜日期：2026-11-20｜維護：root｜審查：同一Astra｜狀態：COMPOSITED_8／ART_REVIEW／使用者NOT_REVIEWED｜分類：本機實驗

[最新V007統一網頁](http://127.0.0.1:8765/viewer/#version=R014-V007&direction=NW&frame=0&inspection=final)可逐格、播放、看圖層及線稿色塊。八相位完整、APNG745ms，F05保留R013、F08明確重用F01。新六相位有完整RIGHT來源，不把FULL可見分片冒充隱藏層。

原生右手細節UNKNOWN、部分鞋別／柄軸、F06護手近空手、回收偏急及F01微肩緣台階仍列REVIEW，不宣稱全美術驗收。來源重播／網頁通過不是人體正確率。

[逐步流程](WORKFLOW.md) · [成功／失敗統計](STATISTICS.md) · [改善與不足](ASSESSMENT.md) · [實際審查](reviews/ASTRA-final-NW-eight.md) · [序列來源](composites/R014-V007/sequence.json) · [call原稿／來源](checks/final-call-provenance.json) · [結果](outcome.json)。
''',encoding='utf-8')
outcome={'id':'R014-OUTCOME-v1','recorded_at_utc':now(),'status':'NW8_PROTOTYPE_DELIVERED_ART_REVIEW_NOT_OWNER_ACCEPTED','version':version,
 'action':'atk01','direction':'NW','logical_frames':8,'unique_final_images':7,'total_duration_ms':745,'requested_image_calls':6,'raw_returned':5,'no_image_calls':1,
 'composite_revisions':7,'same_Luna_session':True,'same_Astra_reviewer':True,'backing_image_model':None,'actual_cost':None,
 'F05_source_byte_identical':sha(r/f'composites/{version}/NW-F05.png')==sha(r.parent/'R013/composites/R013-V003/NW-F05.png'),
 'F08_F01_byte_identical':sha(r/f'composites/{version}/NW-F08.png')==sha(r/f'composites/{version}/NW-F01.png'),
 'full_new_RIGHT_sources_retained':6,'source_RIGHT_anatomical_hand_side':'UNKNOWN','partial_LEFT_support':['F02','F04'],'LEFT_source_F01_F03_F07':'UNKNOWN','F06_LEFT':'retainedF05',
 'body_constant_scale':.8631857661890189,'actual_pivot_canonical':[627.,959.7679596858778],'replay_RGBA_difference':0,'guide_raster_reads':0,
 'selected_checks':'evidence/experiments/R014/checks/selected-V007-A01/report.json','browser':'A03_PASS','canonical_APNG_duration_ms':745,
 'browser_measured_cycle_ms':browser['playback']['cycleDurationsMs'],'art_review':'REVIEW','owner_acceptance':'NOT_REVIEWED','accepted_full_direction_clips':0,
 'retained_flaws':['RIGHT6newposeshandshapeandhilt/pommel/axisnotindependentlyresolved','42sourcepurpleedgepixelsretainalpha','edge-fringe8/8flags','genericanchor5/8flagsinterpretedwithphase','F06guardnearLEFTbracer','F06toF07recoveryabrupt','F01shoulder5pxmicrostep','pairedshoelastindependentpixelprooflimited','inheritedF05rawlayout/axis/bootprojectionlimits'],
 'world_displacement':'runtimeowned;enginevectorunprovided/notapplied','collision_center':'UNKNOWN','full2Dto3Danatomical_skeleton_reconstruction':'NOT_RUN',
 'Skill_modified':False,'Skill_export':'NOT_DONE','source_bundle_status':'LOCAL_PROJECT_PRESERVED_CHECKPOINT_PENDING',
 'next':'ReviewthisNW8prototypeagainstknownflaws;noother7directionsorotheractionsclaimedcomplete.'}
put(r/'outcome.json',outcome)

for phase in sequence['frames']:
 key=phase['id'];outputs=[rel(r/f'composites/{version}/NW-{key}.png')]
 if key in ['F05','F08']:operation='沿用已存在來源格，0新call；F05逐byte保留、F08重用F01。'
 else:operation='實際BODY/完整RIGHT/LEFTdetail來源回圖與近景失敗已落盤；圖集多格共用call，不按邏輯格灌呼叫數。'
 record_event(p,{'event_id':'R014-FINAL-SOURCES-'+key,'round_id':'R014','actor':'root + same Luna','action':'atk01','direction':'NW','frame':key,'stage':'generate','execution':'DONE','verdict':'REVIEW',
  'owner_review':{'status':'NOT_REVIEWED','source':None},'run_label':'R014／atk01 NW完整八格','operation':operation,'reason':'此記錄為整合時來源摘要；原實際時間見逐attempt execution/events，並未把UNKNOWN或無圖當成功。',
  'inputs':[rel(r/'checks/final-call-provenance.json')],'outputs':outputs,'checks':[{'name':'right_hand_detail_source','verdict':'UNKNOWN'}]})
 record_event(p,{'event_id':'R014-FINAL-REVIEW-'+key,'round_id':'R014','actor':'root + astra_art_review','action':'atk01','direction':'NW','frame':key,'stage':'frame_review','execution':'DONE','verdict':'REVIEW',
  'owner_review':{'status':'NOT_REVIEWED','source':None},'run_label':'R014／atk01 NW完整八格','operation':'逐格實圖與源層/遮擋/肩腕/鞋/深淺底及相鄰格審查，已知缺點不清除。','reason':'能讀出相位不代表手別、全骨架或使用者接受已證明。',
  'inputs':outputs,'outputs':[rel(r/'reviews/ASTRA-final-NW-eight.md')],'checks':[{'name':'actual_frame_art_review','verdict':'REVIEW','source':rel(r/'reviews/ASTRA-final-NW-eight.md')} ]})
record_event(p,{'event_id':'R014-NW-SEQUENCE-REVIEW-001','round_id':'R014','actor':'root + astra_art_review','action':'atk01','direction':'NW','frame':'CLIP','stage':'sequence_review','execution':'DONE','verdict':'REVIEW',
 'frame_coverage':[f'F{i:02}' for i in range(1,9)],'owner_review':{'status':'NOT_REVIEWED','source':None},'run_label':'R014／atk01 NW完整八格','operation':'實際按序8格與745ms APNG／HTML播放、首尾重用、後足與pivot代理及局部交接都檢查。',
 'reason':'整段可播放，但RIGHT細節、局部邊緣與回收節奏保留REVIEW。',
 'inputs':[rel(r/'checks/selected-V007-A01/report.json')],'outputs':[{'path':rel(r/f'composites/{version}/sequence.json'),'kind':'SEQUENCE_MANIFEST'},rel(r/'reviews/ASTRA-final-NW-eight.md')],
 'checks':[{'name':'sequence_playback','verdict':'REVIEW','source':rel(r/'checks/browser-NW-eight-A03.json')}]})

entry=p/'00_START_HERE.md';preserve(entry);entry.write_text('''# 八方向劍士分層精靈圖實驗

文件ID：DOC-ENTRY｜版本：0.14｜狀態：NW atk01八格試作可播放／正式驗收0｜日期：2026-11-20（Asia/Taipei）｜維護：root｜美術接受：使用者

最新：[R014-V007／NW／atk01八格](http://127.0.0.1:8765/viewer/#version=R014-V007&direction=NW&frame=0&inspection=final)。從站姿、抬肘、過頭、前踏、主斬、隨揮、回收到原站姿，8格／7份unique PNG，APNG精確745ms。圖層、完整右臂源、線稿／色塊、原圖／mask與每版配方都保留。

這是已製作且可播放的試作，整段ART REVIEW。新RIGHT手別／柄軸與部分鞋型證據有限，F06護手近空手、收腳偏急、F01肩緣小台階及原F05限制照列，不當正式美術驗收。使用者尚未審R014。

[流程及逐步改善](evidence/experiments/R014/WORKFLOW.md) · [統計](evidence/experiments/R014/STATISTICS.md) · [Astra實圖審查](evidence/experiments/R014/reviews/ASTRA-final-NW-eight.md) · [原尺寸圖集](evidence/experiments/R014/composites/R014-V007/NW-spritesheet-4x2.png) · [精確APNG](evidence/experiments/R014/previews/R014-V007/NW-cycle.apng)。

同一網頁：[製作進度](http://127.0.0.1:8765/viewer/?view=progress&action=atk01&direction=NW&run=R014) · [圖像與動作](http://127.0.0.1:8765/viewer/) · [全部方法／實驗HTML](http://127.0.0.1:8765/viewer/?view=workflow)。R014各中間／失敗版仍可選，沒有每版另開網頁。

| 權威／紀錄 | 位置 |
| --- | --- |
| 目前方法／規則 | [METHOD.md](METHOD.md)，仍0.16；R014是有範圍的試產，未普遍升格採用 |
| 文件與證據治理 | [GOVERNANCE.md](GOVERNANCE.md)；結輪後只追加新輪更正，不覆寫 |
| 後續動作與方向 | [ACTION_PRODUCTION_PLAN.md](ACTION_PRODUCTION_PLAN.md)；其他7方向及idle/move/dash/atk02/03/cast/hurt尚未生成 |
| 每步／可見進度 | [WORKFLOW_VISIBILITY.md](WORKFLOW_VISIBILITY.md)、[PRODUCTION_PROGRESS.md](PRODUCTION_PROGRESS.md)，由實際journal投影 |
| 動畫／地面與定位 | [ANIMATION_REVIEW.md](ANIMATION_REVIEW.md)、[action-timeline.json](action-timeline.json) |
| 討論演化與歷史 | [evolution.jsonl](evolution.jsonl)、[各輪完整證據](evidence/experiments) |
| 原3D動作導引 | [R004](evidence/experiments/R004/00_README.md)，不是正式2D美術 |
| 單格修鞋歷史 | [R013](evidence/experiments/R013/00_README.md)，F05保留該成品 |

沿用同一Luna產圖、同一Astra審查。底層影像模型未公開，不從Luna名稱推測。全部專案資料保存在本機；Skill未修改、未匯出／接收／採用證據包。後續整包優化仍需來源crosswalk、hash及既有developing-eval規範，不以本輪回圖率當一般美術正確率。
''',encoding='utf-8')
plan=p/'ACTION_PRODUCTION_PLAN.md';preserve(plan);text=plan.read_text(encoding='utf-8').replace('版本：1.3｜','版本：1.4｜',1);text+='\n\n## 2026-11-20製作狀態補記（R014）\n\natk01/NW八格已形成可播放分層試作R014-V007，8邏輯格／7unique PNG，正式使用者接受仍0。F05沿R013，F08重用F01，F06採F05 BODYhold加新RIGHT隨揮。原門檻未清除：RIGHT手別／柄軸、部分鞋別、殘邊與回收節奏仍REVIEW。其他7方向與後續動作沒有產圖或完成宣告；展開前須沿同一相位定義決定是否保留F06 bodyhold採樣，不能各方向自由猜姿勢。\n';plan.write_text(text,encoding='utf-8')
holdpath=p/'runtime/generation-hold.json';preserve(holdpath);hold=read(holdpath)
for call in calls:
 name=call['attempt'];hold.get('allowed_trial_jobs',{}).pop(name,None)
 if name not in hold.setdefault('completed_trial_jobs',[]):hold['completed_trial_jobs'].append(name)
 if not call['raw_returned'] and name not in hold.setdefault('no_image_trial_jobs',[]):hold['no_image_trial_jobs'].append(name)
hold['note']='R014 six executedcalls,5raw/1moderationnoimage,noautomaticretry. NW8prototypepublished,artREVIEW;allR014allowancesclosed.';holdpath.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'version':version,'calls':6,'returned':5,'no_image':1,'frames':8,'documentation':'updated','allR014callallowances':'closed'},ensure_ascii=False))
