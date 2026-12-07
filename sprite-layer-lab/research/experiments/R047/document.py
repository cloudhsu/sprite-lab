"""Document all phases and retain program, AI and owner boundaries."""
from datetime import datetime,timezone
import json,shutil,sys,re
from prepare import BASE,APP,read,save,sha

def text(p,s):
    with p.open('x',encoding='utf8') as f:f.write(s.strip()+'\n')

def main():
    trial=read(BASE/'contracts/trial-v1.json')
    for row in trial['inputs']:assert sha(APP/row['path'])==row['sha256']
    comp=read(BASE/'checks/composition.json');assert len(comp['frames'])==8 and all(v['high192_to_low16_alpha_pixels']==0 for v in comp['frames'])
    assert sha(BASE/'composites/SINGLE-SOURCE/F03.png')==sha(APP/'evidence/experiments/R046/composites/B.png')
    save(BASE/'reviews/astra-art.json',{'source':'Actual existing /root/astra_art_review final response; root transcription','status':'RETAIN_NE_EIGHT_PHASE_SOURCE_POLICY_CANDIDATE','viewed':'All3backgrounds shouldercloseups F01–F04/F05–F08; two512wholebody boards; sevenuniquephases andF08reuse','improvement':'R046 middle-only absence/reappearance ofinnerbrightcircle removed in orderedframes. Onecapedgefamily acrossall7uniqueposes.','joins':'No newly observed floatingcap,clothcut orbackgroundgap from sourceomission inreviewedviews','phase_observations':{'F01':'Wideoldcap loweredge covers lowered sleeve; smallinnerpurpledot andstraightcuffjoin sharedoriginal','F02':'Bentnavycloth fromcapunderside toforearm, fullouteredge','F03':'Upperarm emergesbehindcapupperedge;capinnerend attachedtoback, sameornamentasneighbors','F04':'Widecap retained, undercapdeepvioletarc sharedboth','F05':'Turns narrowwithshoulder; paleangledline upperarm sharedoriginal','F06':'Narrowcaploweredge andcloth towardbracer, no innercircledesignreturn','F07_F08_F01':'Capwidens onrecovery, commonpurplesleevefringe; F08 returnsF01withoutcapmotifswap'},'not_claimed':'Allanatomy,footcontact,fullother7directions orlive1x motioncorrectness','source_alpha':'Originalrasterunchanged; removingcoveredtop canchangefinalalpha','live1x':'UNKNOWN','owner_acceptance':'NOT_REVIEWED'})
    counts={'image_tool_calls':0,'new_raw_source_images':0,'new_source_raster_layers':0,'direction_policy_candidates':1,'candidate_logical_exposures':8,'candidate_unique_frame_contents':7,'control_logical_exposures':8,'PNG_exports':16,'PNG_unique_contents':14,'control_layer_placements':48,'candidate_layer_placements':40,'source_RGBA_edits':0,'source_position_edits':0,'outside_phase_top_support_RGBA_changes':0,'high192_to_low16_flagged_frames':0,'APNG_packagings':4,'exact_APNG_exposure_decodes':32,'complete_eight_exposure_diagnostic_sequences':2,'AI_policy_cases_reviewed':1,'AI_unique_phases_reviewed':7,'AI_local_source_policy_supported':1,'human_cases_reviewed':0,'human_defects':'UNKNOWN_NOT_REVIEWED','owner_accepted_directions':0,'formal_direction_animations':0,'total_duration_ms':745,'samepose_F08_F01_hold_ms':180}
    save(BASE/'outcome.json',{'status':'RETAIN_NE_ALL8_SOURCE_POLICY_CANDIDATE_WITH_LIMITS','method_used':'0.32','method_after':'0.33','counts':counts,'scope':'NE eightphase shoulder-source consistency/visiblejoin only; originalother7directions andalloriginal64PNGs unchanged','policy':'Useeachphase retained originalBODYcap, omitonlyredundanttop. NotR046metal-core transfer/orderD, andno F03maskcloning.','F03_exact_reference':'R046 baselineB (not D) imagebytes exact','source_alpha':'SourceRGBA untouched; finalRGBA/alpha changes perphase are expectedsourcechoice effect and explicitly counted','remaining':['Common innerpurpledot/undercapvioletedge/paleupperarmline/sleevefringe','Old palm/boots/hiddenarm andgripaxis unknowns','Other7direction sourcepolicies requireindependentgeometry/occlusion decisions','Live1x subjectiveflow/flicker UNKNOWN','Owner artacceptance notprovided'],'roles':{'root':'Preregister,pin85sources,exactexports,APNG/browser/replays,docs/devlog','Luna':'Existingrole unused; no generationcall','Astra':'Existingreviewer same7uniquephase sourcepreflight and3background orderedreview','backing_image_model':'UNKNOWN_NO_NEW_CALL'},'generation_hold':'Active byteunchanged; R043not retried or altered','journal':'L051 afterfinalreview: full-direction policy resolves isolatedphase design difference without asserting general layercount advantage','next':'Surveyotherdirections actualcap ownership/occlusion; NE5layers not universal. KeepW/SWhiddenroots andcurrentlayerorder unless evidence supportschange.','owner_acceptance':'NOT_REVIEWED'})
    # The existing workflow recorder's full-clip schema uses image; the research
    # sequence uses source. This explicit adapter retains one path and hash.
    seq=read(BASE/'sequences/SINGLE-SOURCE.json');manifest={'action':'atk01','direction':'NE','canvas':seq['canvas'],'pivot':seq['pivot'],'frames':[{'id':f['id'],'image':f['source'],'sha256':f['sha256'],'duration_ms':f['duration_ms']} for f in seq['frames']],'playback':[{'id':f['id'],'duration_ms':f['duration_ms']} for f in seq['frames']],'scope':'Eightphase diagnosticcandidate, not owneraccepted clip'};save(BASE/'checks/sequence-stage-manifest.json',manifest)
    text(BASE/'WORKFLOW.md','''# R047：NE完整八格的單一肩甲來源政策

文件ID：LAYER-R047-WF｜2026-11-28｜完整方向診斷候選保留；使用者未接受。使用METHOD0.32，事後流程採0.33。

| 步驟 | 實際操作與證據 | 改善／不足 |
| --- | --- | --- |
| 1 確認現況 | 讀治理、registry、METHOD與R046；上輪來源歸因／拆層／L050提交04c84ee為進展。 | 原64格不換，NE單格候選曾因相鄰紋飾落差暫緩。 |
| 2 逐相位找來源 | prepare.py核8格、85檔hash；原六層重播全RGBA相同，檢查每格BODY／新甲。 | 不是只信retained欄名。舊centroid名稱雖有guide，程式實際以BODY金屬作target；此處只供看圖裁窗。 |
| 3 先凍結對照 | 原6層對每格只撤自己的最後新甲，其他5層原byte／位置／順序不動；一個方向政策候選，零生成。 | 沒有複製F03遮罩，沒有使用R046改序D，也沒有把NE政策套其他方向。 |
| 4 原Astra預審 | 實看七個獨特相位，F05／F06窄甲仍接回上背與袖根；核85來源准一次8格。 | F06BODY沿F05、持劍臂照F06；F08重用F01。只核輸出前來源，非動畫接受。 |
| 5 乾淨透明合成 | export.py對照與候選各8曝光，以既有exporter全透明1254畫布組；只讀正式來源，寫新finalhash/readlog。 | 對照等於原PNG，候選等於各自五層prefix；逐格差異都在被撤頂層非零alpha支撐內。 |
| 6 逐格警示 | 保存差分、頂層支撐、alpha192→16退縮mask，8格該類flag全0；原像素不編輯但最終alpha會變。 | 0警示不證明人體或美術正確。原掌足、浮色、半透明等限制不抹掉。 |
| 7 首尾與時間 | 八曝光745ms，F08直接copyF01檔；各組7個不同PNG內容。原生及512 APNG各2，共4檔32曝光解碼一致。 | 不是8次產圖、不是4個方向。F08→F01同姿勢曝光合計180ms是既有節奏，不另挪格或改時長。 |
| 8 三底與整段靜格 | 原Astra看全部七姿勢、三底肩窗與512全身，未見撤層新增浮甲／斷袖／透底縫。 | F02→F03→F04的中格獨有內圈消失問題已解。原紫點／紫邊／折痕仍保留。 |
| 9 統一檢視器 | 兩個NE完整8格版本，共用原viewer，可逐格、連播、五／六層與來源、各相位3D定位參考；循環軟體時間另測。 | 固定pivot／地面線只核不變，並不替原腳落地或左右鞋通過。source裁窗不是sprite重定位。 |
| 10 可重播與封存 | 從85檔原來源再算16PNG與4APNG，核原檔／hold／父C001，保留配方、mask、所有檢查及評語。 | 凍結後更正追加；程式／AI／作者接受三欄分開。 |
| 11 方法與日誌 | METHOD0.33補完整方向來源政策的逐相位門檻；L051以真實8格結果作新主題，保留舊文與發布清單。 | 不宣稱固定5層最好、整圖生成較優或成本成功率已測；其他7方向仍需各自驗證。 |

```mermaid
flowchart TD
A["R046中格設計落差"] --> B["NE每相位原BODY／新甲來源核對"]
B --> C["85檔與8相位契約／Astra預審"]
C --> D["只撤各自冗餘頂層／不複製遮罩"]
D --> E["各格五層prefix／支撐外RGBA差0"]
E --> F["三底與七獨特姿勢：同一甲緣家族"]
F --> G["8曝光745ms／F08檔案重用F01"]
G --> H["同一viewer／來源重播／凍結與L051草稿"]
H --> I["NE候選保留，作者與live感知未知"]
```
''')
    text(BASE/'STATISTICS.md','''# R047 統計與分母

本輪一個NE方向政策候選。模型呼叫0、新raw0、新來源圖層0；保留既有Luna父素材，不假裝這是8次新產圖。85個輸入檔是來源證據，不是85獨立樣本。

每組8邏輯曝光、7個不同影像內容，F08逐byte重用F01。對照與候選共16PNG、14不同內容；對照48次層貼放、候選40次，surviving來源RGBA和座標編輯0。五層只適用本NE測試，不作跨方向固定層數。

各格完整RGBA差異1604–2336點，逐格明細見checks/composition.json；包含最終alpha變動，原來源RGBA沒編輯不等於成品alpha0差。支撐外全0差、alpha高192降到低16的警示8格全0；這不是人眼缺陷個數或人體通過。

完整八曝光診斷序列2組，共4APNG包裝（原生、512），32個解碼曝光一致。八時間90/90/140/65/65/95/110/90ms，共745ms。F08與下輪F01同姿勢共180ms；不當缺格或多次模型生成。

原Astra來源政策覆核1方向／7獨特相位，支持NE甲緣一致與可見接合；共同紫點／紫邊／折線仍1方向已知缺陷，不加成更多生成失敗。使用者人工檢視未執行，缺陷UNKNOWN、接受方向0；正式方向動畫0。live一倍速感知UNKNOWN，軟體時間紀錄與碼流解碼另列。

沿既有exporter與實際全像素重播，沒有新影像運算器，因此沒有新增單元測試或冒稱全套測試已跑。不能從零呼叫推算整體工時、金錢成本或普遍成功率。
''')
    text(BASE/'ASSESSMENT.md','''# R047 改善與限制

本NE八格候選解決了R046只改中格的紋飾不連續：每個獨特姿勢各自保留原BODY單圈甲緣，F05／F06轉成窄面仍能辨認甲下與袖根。原Astra三底／有序靜格支持保留一方向政策候選，未見本輪新浮甲或露底縫。

來源選擇沿R046基準B而非較複雜的核心改序D，F03PNG與B逐byte相同；這說明能用已驗證來源時未必需要額外部件。並不證明一起生成普遍勝過獨立生成，舊來源與新來源的生成上下文也不相同，不能歸因成一個模型能力比較。

仍保留原甲內小紫點、深紫袖邊、上臂淡色折痕與原掌足／完整臂內軸未知。745ms碼流與瀏覽器軟體時序不證明1倍速主觀順暢。原64格沒被替換，作者接受0。

下一步以其他方向實際來源與遮擋決定政策：W／SW的袖根正確隱蔽時不強加新甲；N／E／SE／S可能依賴已清底後的新甲，NW還有髮頸遮遠肩，不能批次刪頂層。先找代表相位的來源責任，再測整方向，最後整合八向檢查，不把NE5層當全方向配方。
''')
    p=APP/'METHOD.md';s=p.read_text('utf8');assert '版本：0.32' in s;s=s.replace('版本：0.32','版本：0.33',1);s+='''\n## 0.33 從單格變更擴到完整方向的來源政策（R047）

單格來源選擇有支持後，先逐相位核實同方向的可見甲與肩袖遮擋；只有每相位確有可用原來源，才能在完整方向比較同一來源政策。保留每格自己配方、原座標、其他層順序、原時間與完整父來源，不直接複製某一格mask，也不按檔名推斷舊甲已清除。

R047 NE各相位保留原BODY甲、只撤各自冗餘新頂層，候選等於每格原五層prefix。原Astra有序靜格支持甲緣家族一致及可見接合；F03與R046較簡單的B逐byte相同，沒採改序D。這是本NE原來源可用的條件結果，不是固定五層或整圖生成普遍更好。

邏輯曝光、不同影像內容、PNG與APNG包裝分開計。保留原745ms，F08逐byte重用F01；F08到下週期F01同姿勢合計180ms不另重新置中或改節奏。固定地面錨點不認證舊腳型／接地正確。來源RGBA不編輯也不表示撤層後成品alpha不變，差分與alpha警示逐格保存。

完整方向技術重播、逐相位美術覆核、軟體播放時間、live感知及作者接受分欄。其他方向先核來源／遮擋，不能批次刪同名頂層；本NE仍為候選且共同缺陷保留。[流程](evidence/experiments/R047/WORKFLOW.md) · [統計](evidence/experiments/R047/STATISTICS.md)。\n''';p.write_bytes(s.encode());shutil.copyfile(p,BASE/'inputs/METHOD-after-0.33.md')
    p=APP/'00_START_HERE.md';s=p.read_text('utf8').replace('版本0.38','版本0.39',1);lines=s.splitlines(keepends=True)
    for i,line in enumerate(lines[:8]):
        if 'DOC-ENTRY' in line:lines[i]=re.sub(r'狀態：[^｜]+','狀態：R047 NE八格來源政策候選／正式接受0',line)
    lines.insert(4,'2026-11-28 R047零生成NE完整八格：逐相位保留原BODY甲，只撤冗餘新甲；甲緣一致與可見接合有AI支持，原紫邊等缺陷保留。8曝光／7不同影像，原745ms與F08重用F01不變。[完整方向對照](http://127.0.0.1:8765/viewer/#version=R047-SINGLE-SOURCE&direction=NE&frame=0&inspection=final) · [流程](evidence/experiments/R047/WORKFLOW.md)。\n\n');p.write_bytes(''.join(lines).encode())
    p=APP/'EXPERIMENT_PLAN.md';s=p.read_text('utf8').replace('版本：0.33','版本：0.34',1).replace('[METHOD.md](METHOD.md) 0.32','[METHOD.md](METHOD.md) 0.33');s+='\n## R047 NE來源政策候選／其他方向下一步\n\nNE八相位單圈甲緣已有逐相位來源及靜格支持，原745ms／F08回用保留。其他7方向需分清舊甲是否清除、原SOURCE是否能供甲、臂袖或髮頸如何遮擋，再選代表相位試驗；不批次套NE五層。原共同掌足／紫邊缺陷及live感知未知不改，作者接受仍0。\n';p.write_bytes(s.encode())
    prefix='evidence/experiments/R047/';sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    common={'round_id':'R047','actor':'root+existingAstra','action':'atk01','direction':'NE','frame':'CLIP','execution':'DONE','reason':'先核所有相位來源，再擴完整方向；技術、AI及作者接受分開','inputs':[prefix+'contracts/trial-v1.json']}
    for key,stage,verdict,outputs,whole in [('S01-DESIGN','design','PASS',[prefix+'contracts/trial-v1.json',prefix+'reviews/astra-preflight.json'],False),('S02-COMPOSE','compose','PASS',[{'path':prefix+'checks/sequence-stage-manifest.json','kind':'SEQUENCE_MANIFEST'},prefix+'checks/composition.json'],True),('S03-FRAME-REVIEW','frame_review','REVIEW',[{'path':prefix+'checks/sequence-stage-manifest.json','kind':'SEQUENCE_MANIFEST'},prefix+'reviews/astra-art.json'],True),('S04-SEQUENCE-REVIEW','sequence_review','REVIEW',[{'path':prefix+'checks/sequence-stage-manifest.json','kind':'SEQUENCE_MANIFEST'},prefix+'checks/animation-export.json',prefix+'reviews/astra-art.json'],True)]:
        e={**common,'event_id':'R047-'+key,'stage':stage,'verdict':verdict,'operation':'NE八格來源政策：各自原甲、同座標／原時長，候選保留','outputs':outputs,'checks':[{'name':'sequence_playback','verdict':'PASS','source':prefix+'checks/animation-export.json'},{'name':'art_scope','verdict':'REVIEW','source':prefix+'reviews/astra-art.json'}]}
        if whole:e['frame_coverage']=[f'F{i:02}' for i in range(1,9)]
        record_event(APP,e)
    from build_stage_board import build;build(APP)
    p=APP/'evidence/workflows/report-sources.json';v=read(p)
    for suffix,n in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md')]:v['sources'].append({'method':'R047'+suffix,'source_md':prefix+n})
    p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode());from build_workflow_report import build as wb;wb(APP)
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R047_NE_ALL8_SINGLE_SOURCE_CAP_POLICY_CANDIDATE','method_after':'0.33','counts':counts,'record':prefix+'outcome.json'},ensure_ascii=False)+'\n')
    print('R047_DOCUMENTED_NE8_SCOPE_METHOD0.33_OWNER_NOT_ACCEPTED')

if __name__=='__main__':main()
