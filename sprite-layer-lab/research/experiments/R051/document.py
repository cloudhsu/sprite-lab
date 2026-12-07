"""Record complete coverage without converting inherited art or unknowns to passes."""
from datetime import datetime,timezone
import copy,json,shutil,sys
from prepare import BASE,APP,ROOT,DIRS,read,save,sha

def text(p,s):
    with p.open('x',encoding='utf8') as f:f.write(s.strip()+'\n')

def main():
    comp=read(BASE/'checks/composition.json');art=read(BASE/'reviews/art-matrix.json');browser=read(BASE/'checks/viewer-browser.json');ground=read(BASE/'checks/ground-browser.json')
    assert comp['PNG_composition_exports']==128 and art['reviewed_unique_poses']==56 and browser['once_runs']==16 and len(ground['synthetic_cases'])==10
    counts={'image_calls':0,'new_raws':0,'new_source_raster_layers':0,'new_art_frame_candidates':0,'integration_bundles':1,'source_input_files':795,'view_only_reference_files':352,'control_exposures':64,'integrated_exposures':64,'unique_contents_per_group':56,'unique_contents_union':70,'changed_exposures_vs_original':16,'retained_original_exposures':48,'reused_improved_direction_policies':2,'retained_original_directions':6,'layer_placements_CONTROL':327,'layer_placements_INTEGRATED':312,'native_composition_PNGs':128,'native_integrated_atlases':8,'atlas_exact_tiles':64,'APNG_512_files':32,'decoded_APNG_exposures':256,'browser_final_image_decodes':192,'browser_color_guide_decodes':64,'browser_lineart_decodes':64,'browser_3D_phase_checks':128,'browser_ground_line_checks':128,'browser_once_runs':16,'browser_diagnostic_loop_runs':8,'AI_unique_pose_reviews':56,'AI_F08_exact_reuse_checks':8,'AI_facet_slots':336,'AI_explicit_D_unique_pose_rows':17,'AI_explicit_D_facets':19,'AI_explicit_D_exposures_with_F08_reuse':20,'certified_handedness_rows':0,'certified_foot_anatomy_rows':0,'certified_weight_bearing_rows':0,'owner_cases_reviewed':0,'owner_accepted_directions':0,'readside_before_fix_counterexamples_reproduced':2,'readside_additional_static_boundary_fixed':1,'readside_synthetic_cases_passed':10,'new_art_RGBA_edits':0,'new_art_xy_or_order_edits':0}
    assert art['counts']['direction_phase_rows_with_explicit_D']==17 and art['counts']['explicit_D_facets']==19
    save(BASE/'outcome.json',{'status':'COMPLETE_EIGHT_DIRECTION_DIAGNOSTIC_COVERAGE_WITH_KNOWN_DEFECTS','method_used':'0.36','method_after':'0.37','counts':counts,'selection':{'NE':'R047-SINGLE-SOURCE','NW':'R050-POLICY','other6':'OriginalR016-V002; sameart, not6newimprovements'},'AI_summary':'Actual28+28uniquephase reviews showretainedNE/NWcapimprovements, commoncolor/outlineissues andmotionreadabilitylimitations elsewhere.17rows19facets explicitlyD, notexhaustivefailurecount. Allhandedness/footidentity/weightbearing uncertified.','timing':'atk01loopfalse: once745msstopafterF08; diagnosticloop separate with180ms sameposeboundary. Browsercallbacks notGPUvideo orlive1xperception.','readside_improvement':'Framegroundmetadata consumedonlywhenmatchesrecipe, currentauthorityindependentofmissingbase;cacheversionsbound;source/lineart/color/3Dlinks restored innewmaster. No artpixelchange attributedtoreadsidefix.','roles':{'root':'Pin795inputs,exact128exports/8atlases/32APNG,replays/UIreadsidefix andbrowserchecks,structuredAItranscription/docs/viewer','Astra':'Existingreadonlysourcepreflight,actualall56posevisualreviewandreadsidecodereview','Luna':'Existingrole notinvoked; no generationcall','backing_image_model':'UNKNOWN_NO_MODEL_NAME_IN_HISTORICAL_TOOL_RESULT'},'unresolved':['S/F02axillaryclothpoint crossbackgroundvisible','N/F05primaryslashreadability weak inrearview, notproven3Dgeometryerror','SW/F07thicksleeve andW/F07rearprotrudingelbow','Retainedpurpleedges/steppedink andothermatrixnotes','Anatomicalhand/bootidentity,occludedgrip/limb/blade andweightbearingUNKNOWN','Subjective1xmotionUNKNOWN','AuthorNOT_REVIEWED'], 'next':'R052boundedS/F02 nativeprefix/source attribution before newvisibilitycontract. Keepall128R051art unchanged. Otheractions retainexistingplan.','journal':'EvaluateL054 asoneintegrationcoverage story withactualreviewmatrix andsource status, notclaim64newdraws orall8accepted.','owner_review':{'status':'NOT_REVIEWED'}})
    text(BASE/'WORKFLOW.md','''# R051：八方向64曝光的條件整合與分項覆核

文件ID：LAYER-R051-WF｜2026-11-28｜完整診斷覆蓋，已知缺陷仍在，作者尚未驗收。METHOD0.36→0.37。

| 步驟 | 做了什麼、實際證據 | 改善／不足與改案依據 |
| --- | --- | --- |
| 1 接前階段 | 讀治理、registry、METHOD、action timeline/catalog、FB-056及R049/R050交付；上輪局部E、完整NW、L053與遠端849f35a是進展。 | 原掌足／握持等未知不消失，不停在計畫。 |
| 2 凍來源選擇 | 795檔輸入hash；NE逐格R047、NW逐格R050，其他六向原R016；原64格另作對照。原327貼放，實際選版312。 | 六向48曝光仍同原圖，不當新改善。來源含原圖、配方、完整父件及權威快照，795不是樣本數。 |
| 3 先定播放契約 | atk01.loop=false，主版本once播完F08曝光才停；原8時長745ms；循環另外標診斷。 | F08回用F01，診斷跨週期同姿勢180ms不是缺格。 |
| 4 原Astra預審 | 795hash及兩組128來源／順序／xy／pivot／預期PNG全部核對。 | 只准既有素材整合供全向美術檢視，不把出檔放行當人體通過。 |
| 5 新透明畫布重播 | 兩組各64張1254PNG，逐RGBA並逐檔hash等選定父PNG。共70不同檔內容；每組56。 | 原來源RGBA、xy、mask與順序0改；選用既有兩向政策不是64次產圖。 |
| 6 原生圖集與動畫 | 8張5016×2508整合圖集，64格逐RGBA相同；32個512APNG＝兩組×8向×once/診斷loop，256曝光解碼全同。 | 包裝不當32個候選；原生逐格仍1254，縮圖只供顯示。 |
| 7 全56姿勢看圖 | 原Astra先沿各向F01–07，再橫看相位；六欄各留局部支／缺／遮／細。8個F08另核回用。 | 336欄多值旗標可並存；17獨特格位19欄明標缺，不能以可見靴位支持認證左右鞋或承重。 |
| 8 如實列未知 | 表內每格保留肩甲、肩肘腕、握持刃柄、空手、靴位及相位依據。逐手身份與左右靴未認證，缺陷數未知，不填0。 | N/F05辨讀弱不當3D刃長錯；W/NW手柄重投影不當穿模。作者接受0。 |
| 9 查可見地面讀側 | 原讀側只讀相機，候選未帶相機時有ground_y也沒線。保留舊JS，AD001補當格宣告與配方核對。 | 與素材選版因素分開，沒改人物圖。原綁hash不回寫。 |
| 10 保留讀側失敗演化 | AD001又借首格地面，實測current940卻畫960、當格無來源仍借960；AD002改當格線／標籤／說明，升快取版本。 | 原Astra再指出首格讀不到會清有效當格；AD004讓首格只供比較，缺基準省十字／Δ但留當格線／圓。各前版、收據保留。 |
| 11 單一入口全功能 | AD003補原相機與352份看圖參照，歷史線稿／色塊／父件另列，不混入正式圖層。主一次、另循環；無hash預設主一次。 | 192final解碼含循環重用64、64色塊、64線稿；128個地面與3D格檢查。最終載入碼重新跑完整QA。 |
| 12 邊界與不移圖 | 普通快取實讀R051.2/hash；10合成metadata案例、舊相機回退、toggle前後人物src/尺寸/位置同；16once停F08、8loop回首，390寬無橫溢。 | 人物固定錨點不等於腳踩地／承重，軟體callback不等於GPU逐幀或主觀1x接受。 |
| 13 可追溯封存 | 重播128PNG、32APNG及8圖集；保原R01664PNG、選用父C001、hold與舊稿。來源配方、mask、判讀、UI前後與失敗全留。 | 程式完整性與AI美術旗標分欄；凍結後更正追加。 |
| 14 新優先序 | 下一個最有價值小對照S/F02尖布角，先原位逐層歸因供色者，再立遮擋契約；N/F05另查姿勢／投影／來源。 | 本輪未修這些缺陷。擬L054分享整包覆蓋與分項結果，其他動作維持規劃。 |

```mermaid
flowchart TD
A["兩向已驗政策／六向原版保留"] --> B["795輸入／八向128原位對照"]
B --> C["8原生圖集／32一次或診斷APNG"]
C --> D["原Astra全56姿勢／336分項欄"]
D --> E["17格19欄明標缺／手別承重未知"]
B --> F["地面與底稿讀側實際顯示檢查"]
F --> G["保留前版與反例／當格來源獨立"]
G --> H["主一次停F08／另診斷循環"]
E --> I["同一master檢視／作者尚未驗收"]
H --> I
I --> J["整包重播封存／S F02下一輪歸因"]
```
''')
    text(BASE/'STATISTICS.md','''# R051 統計與分母

來源輸入795檔含原圖、圖層、配方、權威快照；檢視參照352檔另綁，部分與輸入重疊，不能相加當1147個獨立樣本。模型呼叫0、raw0、新部件0、新美術格候選0；整合包1，重用兩個既有方向政策，六方向保留原版。

CONTROL與INTEGRATED各64曝光、56不同內容；128個原生PNG共70份不同內容。NE/NW共16曝光與原版不同，其餘六向48曝光逐byte同原圖。原327與整合312貼放只描述此選版，不代表少15次產圖或總成本降低。原生圖集8張／64格，不另算美術樣本。

32個512 APNG為兩組×8方向×2播放模式，256個解碼曝光一致。主atk01只播一次745ms，停在F08曝光結束；診斷loop另存，首尾同姿勢180ms配置保留。8曝光7內容與一次／循環語意分開。

原Astra兩批實看56獨特姿勢，F08另核8次回用。6分項×56＝336欄，因同欄可支＋缺／未知，共368個旗標：250局部支持、57細節不足、42遮擋、19明標缺。19欄涉及17不同方向格；加F08重用涉及20/64曝光。明標D計數不是全部缺陷、生成失敗率或作者拒絕率；NE/F07等未明標D的色邊文字仍保留。不能把250局部支持當250個合格肢體。

手別認證0、左右靴認證0、實際承重認證0；這些缺陷數未知，不能寫零。使用者人工檢視0、接受方向0；AI看圖與作者接受分開。

瀏覽器final解碼192＝兩主組128＋循環版重用64；色塊64、線稿64、3D格128、地面線格128。16次主once與8次診斷loop為各向／模式軟體觀測，不是24新動畫。逐次時間與末格曝光見viewer-browser.json，未當GPU錄影或主觀一倍速通過。

讀側修正有2個實際重現反例（當格940借首格960／無當格來源借線），再修1個靜讀指出的首格不可讀邊界。10合成metadata案例及舊相機／真格／toggle檢查通過；與128合成完整性失敗數0分欄。一次複雜inline命令被PowerShell拒絕，保留命令未執行收據，不當產圖失敗。
''')
    text(BASE/'ASSESSMENT.md','''# R051 八向整合改善與優先序

本輪把NE R047、NW R050和六向原R016放在同一可重播64曝光包。每格原值／位置／順序保留，16曝光沿既有改善、48曝光原版不動。完整性驗證擴至全部方向、一次播放與診斷循環、原生圖集、線稿色塊和3D／地面實際顯示，不再只核已改善兩向。

全56姿勢AI覆核保留可見證據與未知。F03八向過頭可辨，F05在E/W、斜向、正面與背面辨讀差很多；N主斬仍近似劍停頭頂，這是2D辨讀問題，不足以判真實3D刃長或腕不可達。W/NW隨揮的手柄投影重疊保留未知。原靴位描述不認證左右鞋或實際承重。

顯示層也可能製造假把關：有ground_y不等於畫出了線。AD001–AD004保留程式與反例，最終以當格有效權威畫線／標籤，首格只比較，沒有首格也不抹掉有效當格。快取版本與實際載入hash、不同尺寸／缺失宣告／舊相機及不移圖另驗。這是觀測可靠性改善，不是人物美術改善。

下一步優先S/F02：腋下深布尖角跨底可見，F01/F03可比。先固定現行BODY、袖座、持劍袖、肩甲及原生點，按序定位尖端與斜色線供色者。只有身份確定才另立單因素可見遮罩對照，保護真正袖／甲／手劍，檢查不換成胸袖洞；本輪未改。N/F05另需姿勢與投影對照，不先縮刃或拉臂。

這不是八向完成美術接受：17獨特格位19欄明標缺，另有色邊備註及掌向、握持、左右鞋、遮住骨長等未知。真正衣料深度與一倍速觀感仍未知；作者尚未驗收。整體研究持續，其他動作仍按既有階段門檻規劃。
''')
    text(BASE/'READSIDE.md','''# R051 檢視器讀側演化

素材選版契約v1未重寫。原綁viewer/motion-reference.js逐byte保存在inputs/motion-reference-before.js；AD001補當格宣告，AD002修首格借線與快取，AD003綁352個原相機／底稿／父件參照，AD004補缺首格仍留有效當格及主入口once、模型未回傳用語。各階段前版與收據保留。

checks/ground-before-defects.json是在實際舊AD001載入碼用合成metadata重現兩反例：有效current940畫960、缺current仍畫960。不是實際人物有這些數值；原圖沒動。Astra後續靜讀發現首格讀不到會清當格，AD004再修，不能把先前6案例PASS冒充已涵蓋缺基準。

最終checks/ground-browser.json涵蓋10個合成情境（有效但不同Y、缺宣告、錯canvas/pivot、越界/非有限Y、缺／無canvas／不同canvas首格、缺當格），另驗R004舊相機、真格與toggle前後src/尺寸/座標。缺失URL是刻意合成測試，非正式素材缺檔。cache啟用，實際R051.2 JS hash讀回吻合。前版9案例與AD002全向QA收據另存history，最終版又跑完整全向QA。

橘線是宣告地面基準或原相機世界原點投影，不是雙足同Y落地／實際承重線。首格十字只用來比pivot，當格圓與線由當格有效配方/宣告決定；首格失效省比較，不造假Δ=0。世界位移由引擎管理，這輪不另加入任何像素位移，未提供數值不猜零。

新主R051-INTEGRATED是無hash預設，依atk01只播一次停末格。R051-INTEGRATED-LOOP明列循環診斷、共用同64PNG，不另當方向候選。原lineart/color/complete-parent是歷史參照，不列正式合成層；3D亦只讀metadata。工具未回傳的底層影像模型名稱記UNKNOWN，不推成供應商未公開的事實。
''')
    p=APP/'METHOD.md';s=p.read_text('utf8');assert '版本：0.36' in s;s=s.replace('版本：0.36','版本：0.37',1);s+='''\n## 0.37 整包覆蓋、可見支持與接受分欄（R051）

跨方向整合以凍結來源選擇為準，逐格新透明畫布重播、保原xy/順序/完整父件。NE/NW既有政策與六向原版可同包診斷，必須標出48曝光原版保留，不能當64新畫或8向新改善。曝光、不同內容、圖集／動畫包裝與模型呼叫分開，主atk01依契約只播一次，循環另標診斷。

全向驗證沿各向有序相位再橫看同一相位，每格分甲袖、持劍肩肘腕、握持刃柄、空手、靴位、相位。局部支持可與缺陷／遮擋／細節不足同欄並存，不把可見握拳當手別，或靴位當左右鞋／承重。明標缺陷欄位不是全部缺陷數，更不是生成失敗或作者拒絕率；未知不填零。

檢視器亦需實測讀側：declaredground先核實際recipe尺寸/pivot，線與標籤讀當格有效來源；首格僅供比較，缺失不抹掉有效當格。底稿／3D與實際層分開，快取URL/hash及正常快取載入另核；檔案存在不代表顯示正確。固定地面／軟體播放不認證承重或主觀1x接受。[全流程](evidence/experiments/R051/WORKFLOW.md) · [分項覆核](evidence/experiments/R051/reviews/ART_MATRIX.md) · [讀側](evidence/experiments/R051/READSIDE.md)。\n''';p.write_bytes(s.encode());shutil.copyfile(p,BASE/'inputs/METHOD-after-0.37.md')
    p=APP/'00_START_HERE.md';s=p.read_text('utf8').replace('版本0.42','版本0.43',1).replace('狀態R050 NW八格肩甲候選／正式接受0','狀態R051八向條件整合／已知缺陷保留／正式接受0',1);lines=s.splitlines(keepends=True);lines.insert(4,'2026-11-28 R051：八方向64曝光整合，NE/NW沿既有政策、其餘六向原版保留；主動作一次745ms停F08、循環另列。原Astra全56姿勢6欄覆核，17格19欄明標缺，手別／左右靴／承重未認證，作者尚未驗收。[整包檢視](http://127.0.0.1:8765/viewer/#version=R051-INTEGRATED&direction=NW&frame=0&inspection=final) · [流程](evidence/experiments/R051/WORKFLOW.md) · [分項結果](evidence/experiments/R051/reviews/ART_MATRIX.md)。\n\n');p.write_bytes(''.join(lines).encode())
    p=APP/'EXPERIMENT_PLAN.md';s=p.read_text('utf8').replace('版本：0.37','版本：0.38',1).replace('[METHOD.md](METHOD.md) 0.36','[METHOD.md](METHOD.md) 0.37');s+='\n## R051八向整合與下一優先S/F02\n\n完整64曝光／56不同姿勢、實際312貼放已驗；六向48曝光仍原版。全56姿勢分項AI覆核留17格19欄明標缺及手別／左右靴／承重未知。下一個有界對照S/F02尖布角先原位歸層，確定袖座／真袖／BODY供色後另凍可見性試驗；N/F05動作辨讀另查原姿勢投影，不先修幾何。其他動作規劃不變，作者接受仍0。\n';p.write_bytes(s.encode())
    # Current action index becomes a truthful projection of the new prototype;
    # the v4 phase input is retained byte-for-byte above, all other actions stay.
    p=APP/'action-catalog.json';catalog=read(p);assert catalog['version']==4;before_actions=copy.deepcopy(catalog['actions']);atk=next(v for v in catalog['actions'] if v['id']=='atk01');old=copy.deepcopy(atk['trial_production']);atk['trial_history'].append(old);atk['trial_production']={**old,'version':'R051-INTEGRATED','directions_with_eight_frames':8,'policy_selected_directions':['NE','NW'],'original_art_retained_directions':['N','E','SE','S','SW','W'],'reused_policy_versions':{'NE':'R047-SINGLE-SOURCE','NW':'R050-POLICY'},'owner_accepted_directions':0,'source':'evidence/experiments/R051/outcome.json','historical_shoulder_repair_counts_note':'Existing6/2repaircoverage inherited; R051 doesnotclaim6newrepairs.'};atk['status']='EIGHT_DIRECTION_INTEGRATED_DIAGNOSTIC_ART_REVIEW';atk['purpose']='Conditional8direction sourceintegration:NE R047,NW R050,other6original. Keepvisibledefects/unknowns; notowneracceptance.';catalog['version']=5
    assert [v for v in before_actions if v['id']!='atk01']==[v for v in catalog['actions'] if v['id']!='atk01'] and atk['loop'] is False and atk['frame_count']==8
    p.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());shutil.copyfile(p,BASE/'inputs/action-catalog-after-v5.json')
    sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    prefix='evidence/experiments/R051/';matrix={(r['direction'],r['frame']):r for r in art['rows']};coverage=[f'F{i:02}' for i in range(1,9)]
    for direction in DIRS:
        manifest={'path':prefix+'checks/stage-manifest-'+direction+'.json','kind':'SEQUENCE_MANIFEST'}
        common={'round_id':'R051','actor':'root+existingAstra','action':'atk01','direction':direction,'execution':'DONE','inputs':[prefix+'contracts/trial-v1.json'],'owner_review':{'status':'NOT_REVIEWED','source':None}}
        for label,stage,verdict,outputs in [('DESIGN','design','PASS',[prefix+'contracts/trial-v1.json',prefix+'reviews/astra-preflight.json']),('REUSE','generate','NOT_APPLICABLE',[manifest,prefix+'checks/composition.json']),('COMPOSE','compose','PASS',[manifest,prefix+'checks/composition.json']),('SEQUENCE','sequence_review','REVIEW',[manifest,prefix+'checks/animation-export.json',prefix+'checks/viewer-browser.json',prefix+'reviews/art-matrix.json'])]:
            e={**common,'event_id':'R051-'+direction+'-'+label,'frame':'CLIP','stage':stage,'verdict':verdict,'operation':'八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收','reason':'原版保留不當新改善；技術／AI／未知與作者接受分欄','outputs':outputs,'checks':[{'name':'sequence_playback','verdict':'PASS','source':prefix+'checks/animation-export.json'},{'name':'AI_art_matrix','verdict':'REVIEW','source':prefix+'reviews/art-matrix.json'}]}
            if stage!='design':e['frame_coverage']=coverage
            record_event(APP,e)
        for i in range(1,9):
            key=f'F{i:02}';review=matrix[direction,'F01' if i==8 else key];bad=any('VISIBLE_DEFECT' in v['statuses'] for v in review['facets'].values());record_event(APP,{**common,'event_id':'R051-'+direction+'-REVIEW-'+key,'frame':key,'stage':'frame_review','verdict':'FAIL' if bad else 'REVIEW','operation':'AI六欄分項覆核；'+('F08逐byte沿F01同圖，不另算獨特姿勢。' if i==8 else '')+('有明標可見問題，非作者拒絕。' if bad else '局部支持與未知並存，不當整格通過。'),'reason':'手別／左右靴／承重未認證，作者尚未驗收','outputs':[prefix+'reviews/art-matrix.json',prefix+'composites/INTEGRATED/'+direction+'/'+key+'.json'],'checks':[{'name':'actual_AI_stills','verdict':'FAIL' if bad else 'REVIEW','source':prefix+'reviews/art-matrix.json'}]})
    from build_stage_board import build;build(APP)
    p=APP/'evidence/workflows/report-sources.json';v=read(p)
    for suffix,name in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md'),('-art-matrix','reviews/ART_MATRIX.md'),('-readside','READSIDE.md')]:v['sources'].append({'method':'R051'+suffix,'source_md':prefix+name})
    p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());from build_workflow_report import build as wb;wb(APP)
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R051_FULL8_SOURCE_INTEGRATION_AND_56_POSE_REVIEW_WITH_LIMITS','method_after':'0.37','counts':counts,'record':prefix+'outcome.json'},ensure_ascii=False)+'\n')
    print(json.dumps({'status':'R051_DOCUMENTED_ALL8_REVIEW_AND_UNKNOWNS','method_after':'0.37','AI_unique_rows':56,'explicit_D_rows':17,'action_catalog_version':5,'other_actions_unchanged':True}))

if __name__=='__main__':main()
