"""Keep source choice, split compatibility, order and temporal design distinct."""
from datetime import datetime,timezone
import json,sys,shutil
from register import BASE,APP,read,save,sha

def text(p,s):
    with p.open('x',encoding='utf8') as f:f.write(s.strip()+'\n')

def main():
    contract=read(BASE/'contracts/trial-v1.json')
    for row in contract['inputs']:assert sha(APP/row['path'])==row['sha256']
    comp=read(BASE/'checks/composition.json');assert (comp['A_B_source_choice_changed_RGBA'],comp['B_C_ownership_changed_RGBA'],comp['C_D_layer_order_changed_RGBA'],comp['C_D_alpha_changed'])==(2266,0,247,1)
    save(BASE/'reviews/astra-art.json',{'source':'Actual existing /root/astra_art_review replies after threebackground and orderedsequence reviews; root transcription','single_frame':'B singlecap visualbaseline preferred; D retained as decomposition candidate, not proven more natural thanB','A_D':'One readable silvercap instead of two nestedbrightarcs; improvement alreadyexists A_B','D_B_regression':'No observed clothcut, newbackgroundgap, darkfoldbreak or shoulderdisconnection in native3backgrounds6x and512wholebody','crossframe':'F02innerbrightarc disappears F03D and reappearsF04; visible in3x shoulderstrip and512 wholebody, changeddesign fromA_B. No added shoulder separation observed.','sequence_verdict':'HOLD_SINGLE_FRAME_REPLACEMENT_FOR_DESIGN_INCONSISTENCY','live1x':'UNKNOWN','alpha':'SourceRGBA values transferred unchanged; C_Dfinalalpha onepixel253→254, exactunion73283/289 same before intermediate8bit rounding. Do not claimfinalalpha0diff.','owner_acceptance':'NOT_REVIEWED'})
    counts={'fixed_cases':1,'image_tool_calls':0,'new_source_images':0,'original_control_A':1,'singlecap_baseline_B':1,'compatibility_control_C':1,'candidate_D':1,'composition_PNGs':4,'derived_layers':2,'moved_parent_pixels':2418,'A_B_changed_RGBA':2266,'B_C_changed_RGBA':0,'C_D_changed_RGBA':247,'C_D_changed_alpha_pixels':1,'changed_alpha_max_levels':1,'order_difference_outside_actual_overlap':0,'targeted_standard_tests':3,'diagnostic_sequences':2,'APNG_files':4,'exact_frame_decodes':12,'AI_local_cases_reviewed':1,'AI_local_decomposition_supported':1,'AI_sequence_design_held':1,'human_cases_reviewed':0,'human_defects':'UNKNOWN_NOT_REVIEWED','owner_accepted':0,'new_formal_frames':0,'new_complete_eightframe_animations':0}
    save(BASE/'outcome.json',{'status':'LOCAL_DECOMPOSITION_SUPPORTED_TEMPORAL_DESIGN_HELD','method_used':'0.31','method_after':'0.32','counts':counts,'scope':'NE/F03 only; sourcepolicy A_B removes duplicate. Coreownership B_C exact, order C_D changes overlap247 inclalphaonelevel. No claim D is better than B.','core_boundary':'Only identifiable2418metalcore pixels; mixededge anddarkoutline remain BODY, not completecap asset','crossframe':'Newmiddle-only design drop ofinnerbrightarc relative to originalF02/F04; do not replace existingNE clip','live1x':'UNKNOWN','source_role':'ExistingAIorigin enum, not formalartapproval','models':{'Luna':'Existing role retained, no call','Astra':'Existing reviewer reused','backing_image_model':'UNKNOWN_NO_NEW_CALL'},'generation_hold':'Active byteunchanged, R043 not retried or altered','next':'R047 should preregister NE all8phases single-sourcecap policy after checking eachactualsource andocclusion; no cloningF03mask, no full8direction aestheticacceptance inferred.','journal':'L050 planned: singleframe silverarc reduction causes crossframe design discontinuity; one topic forR045+R046','owner_acceptance':'NOT_REVIEWED'})
    text(BASE/'WORKFLOW.md','''# R046：原甲拆層能重播，單格替換卻改變跨格設計

文件ID：LAYER-R046-WF｜2026-11-28｜單格拆層有支持；序列替換暫緩；使用者未接受。

| 步驟 | 做了什麼與證據 | 改善／不足 |
| --- | --- | --- |
| 1 接收來源對照 | R045凍結44檔：NE/F03外弧BODY舊甲、內弧新頂層；關新甲仍有連續袖肩。 | 不是只憑兩道線認定有兩個物件。舊R016本來已有雙邊STYLE REVIEW。 |
| 2 固定金屬核心 | register.py先選原BODY的中性金屬連通區2418點，native bbox[646,577,713,636)，alpha242–255；鎖mask、原圖hash、單一D候選。 | 混色邊、暗線、布交界仍BODY；不聲稱完整甲輪廓已分離，也不畫被遮住軀幹。 |
| 3 三項安全測試 | 標準unittest查原RGBA原值搬移、原來源不變、半透明同層位重播與拒絕軟mask。 | 只測新增分割器，非全套或人體判定。 |
| 4 原Astra預審 | 實看BODY及6倍mask，認可可辨金屬核心；先通過B/C精確重播才准D。 | C/D須分別歸到socket-only、front-only、both重疊，不能合併成單層責任。 |
| 5 分割原值 | partition_core.py把選中完整RGBA搬到新core層，原BODY同點清零；uint16逐頻相加還原原BODY。 | 原來源不回寫；衍生BODY／core各自alpha歸屬改變，不能誤寫成兩新層都未變。 |
| 6 A→B來源選擇 | A原六層，B沿R045關冗餘新甲五層。 | 2266RGBA變動，雙銀弧消失在此已成立。不是拆層或改順序的功勞。 |
| 7 B→C原位拆層 | core緊接BODY、仍在socket與RIGHT-front後。 | 全畫布RGBA差0；證明相容重播，沒有新增美術改善。 |
| 8 C→D只改順序 | 相同BODY/core檔，只把core移到RIGHT-front後。 | 247交疊點變動：socket-only174、front-only24、both49，支撐外0。單一D到此即停。 |
| 9 透明度核對 | 原生(658,620)輸出alpha253→254。精確有理union兩序均73283/289≈253.57439。 | 原來源alpha搬移原值，8位逐步合成取整有一級差；不補值掩蓋，也不宣稱最終alpha0差。 |
| 10 三底與512看圖 | Astra看淺／深藍／青底6倍及512全身：D單甲、暗折線連續，未見新切布或透底縫。 | B仍是單甲外觀基準，未證明D更自然。D只有可控金屬核心的技術價值。 |
| 11 同方向短序列 | 另凍結追加契約，使用NE原F02/F04，F03分別A/D，90/140/65ms一次停末格；4APNG、12格解碼精確。 | 沒有誤用之前SE鄰格。這是兩條三格診斷，不是完整攻擊。 |
| 12 跨格判讀 | 原A三格有雙銀弧；D中格少內圈，前後格又出現。3倍肩窗及512可辨，未新增肩袖斷開。 | 單格局部可留，NE序列替換暫緩；實際一倍速是否感到閃動仍UNKNOWN。 |
| 13 方法與交付 | METHOD0.32採原值分割、來源／相容／順序分因、原alpha與匯出alpha分列、跨格設計檢查。 | 不自動套F03mask到其他格；下一輪先審NE各相位單來源政策。 |
| 14 保留資料 | 原父完整BODY／RIGHT與raw按hash引用，兩衍生層、四配方、mask、alpha證據、短序列、檢查、評語皆保存；沿統一viewer與L050日誌。 | 原64格不改，正式格／作者接受0。凍結後只追加更正。 |

```mermaid
flowchart TD
A["R045雙來源甲歸因"] --> B["先鎖2418點原金屬核心"]
B --> C["原RGBA搬層／三項測試／Astra預審"]
C --> D["A到B去重複來源：少一圈銀弧"]
D --> E["B到C拆層原位：RGBA差0"]
E --> F["C到D改序：247交疊點與1級alpha取整"]
F --> G["單格接合可留／B視覺基準"]
G --> H["同NE鄰格：中格紋飾消失又出現"]
H --> I["序列暫緩／下一輪各相位來源一致性"]
```
''')
    text(BASE/'STATISTICS.md','''# R046 統計與判準

一個固定NE/F03案例，產圖呼叫0、新模型來源0。四份透明輸出A/B/C/D中，A原雙甲控制、B單甲視覺基準、C相容性控制，唯一候選D。B、C輸出PNG位元完全相同，仍分別保留其配方責任；不能當兩個獨立成功樣本。

原BODY2418點RGBA轉移為兩份衍生層；原父完整來源未改，搬出的每個像素原值不變。衍生BODY的這些點清空、core接收，逐頻相加還原；不是宣稱兩個新圖層alpha都不變。外圈深墨／混邊仍在BODY。

A→B有2266點RGBA差；B→C0；C→D247。後247中socket-only174、front-only24、both49。這是同一操作的分區，不能重複加總成更多缺陷。C/D最終alpha有1點一階差，原來源alpha沒有重畫；精確union相同，逐步8位取整不同。

標準unittest3項通過，實際全RGBA重播與疊序支撐查核各自有收據。沒有新增自製測試框架，也不宣稱全套回歸已跑。

原Astra單格覆核1案例支持可拆核心、沒有觀察到新肩袖斷接，但不證明D較B自然；有序靜格跨格覆核1組判序列紋飾不一致，暫緩替換。兩種判讀可同時成立。使用者人工檢視未執行，缺陷UNKNOWN、接受0。

短序列2組，4個不同RGBA格（共同F02/F04＋A/D F03），6個邏輯曝光。4個APNG包裝、12格解碼精確，90/140/65ms共295ms；不是4個完整方向。新正式格0、新完整八格方向0，一倍速主觀感知UNKNOWN。
''')
    text(BASE/'ASSESSMENT.md','''# R046 改善、限制與下一步

可重現的方法改善有三件事：原BODY金屬核心能原值抽層、原位RGBA精確重播；來源選擇與疊序影響可分別量測；原alpha不重畫也不表示改序後每個8位匯出alpha都必定相同。原父圖與完整臂劍來源均保留。

單甲外觀的改善在撤除冗餘新甲就成立；D不是比B更美的證據。D保持局部接合，但甲面紋飾在原相鄰格仍雙圈、中格變單圈，形成可辨設計落差。因此只保留單格候選，不套入NE原動畫。這不是靠1倍播放測得閃動：本輪AI看有序靜格，live仍UNKNOWN。

下一步最有價值的是NE八相位的單一肩甲來源政策：先逐格確認BODY可見甲與遮擋，再比較整方向原版／單來源序列，保留F08重用F01和原時長。不能直接複製F03mask到其他相位，亦不能把本NE局部結論套八方向。其他掌向、鞋別、完整臂／柄內軸未知不變。
''')
    p=APP/'METHOD.md';s=p.read_text('utf8');assert '版本：0.31' in s;s=s.replace('版本：0.31','版本：0.32',1)
    s+='''\n## 0.32 原值抽層、來源與疊序分開驗證（R045／R046）

在固定座標的原BODY可確認金屬核心時，可用明列的二值0/255遮罩把完整RGBA搬到獨立層，BODY同點清零；原值逐頻uint16相加應還原父圖。混色邊／暗輪廓／材質不明處保留原層，不宣稱已分出完整部件。保留完整父BODY與臂劍來源，不猜畫遮住的軀幹。

先把新層緊接原BODY，驗全RGBA精確重播，再只改層序。來源選擇A→B、抽層相容B→C、疊序C→D分欄，改序差異只能落在該部件與被跨過層的實際交疊，socket-only／arm-only／both不能混成單層成因。像素原值轉移不等於衍生圖層沒改，RGBA搬移與補畫應分開。

原來源alpha保持原值，不保證改序後8位合成alpha逐位相同。R046同一點未量化union均73283/289，但逐步取整輸出253／254，原始資料與輸出差異照實保存，不輸出後補值掩蓋。仍須記本次final hash與readlog，歷史來源不可冒充新輸出。

單格可讀仍要查相鄰格的服裝設計元素。R046移除中格內銀圈後，原NE前後格仍雙圈，故只留單格、不替換動畫。這是有序靜格設計差異，不當作1倍播放感知證明。下一輪按各相位來源／遮擋立契約，再擴整方向；不同方向不共用同一mask或層序。[R045來源](evidence/experiments/R045/WORKFLOW.md) · [R046流程](evidence/experiments/R046/WORKFLOW.md) · [統計](evidence/experiments/R046/STATISTICS.md)。\n'''
    p.write_bytes(s.encode());shutil.copyfile(p,BASE/'inputs/METHOD-after-0.32.md')
    p=APP/'00_START_HERE.md';s=p.read_text('utf8').replace('版本0.37','版本0.38',1);lines=s.splitlines(keepends=True);lines.insert(4,'2026-11-28 R045／R046零生成：NE/F03雙銀弧分屬BODY舊甲與新頂層。原金屬核心2418點可抽層原位重播0差，改序247交疊點含1點alpha取整差；單格接合可留，但原鄰格仍雙圈，NE序列替換暫緩。[四階段與三格對照](http://127.0.0.1:8765/viewer/#version=R046-D&direction=NE&frame=1&inspection=final) · [流程](evidence/experiments/R046/WORKFLOW.md)。\n\n');p.write_bytes(''.join(lines).encode())
    p=APP/'EXPERIMENT_PLAN.md';s=p.read_text('utf8').replace('版本：0.32','版本：0.33',1).replace('[METHOD.md](METHOD.md) 0.31','[METHOD.md](METHOD.md) 0.32');s+='\n## R045／R046後續：NE整方向來源政策\n\n先逐相位核實原BODY可見肩甲與臂袖遮擋，再比較八格原版／單一肩甲來源，勿複製F03mask或強迫遮住部分可見。單格抽核心原位0差不等於序列採用；中格內圈消失、前後仍有的紋飾差已暫緩R046替換。保留F08重用F01、原時長與完整父來源；一倍速感知UNKNOWN與作者接受0另列。\n';p.write_bytes(s.encode())
    prefix='evidence/experiments/R046/';sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    for key,stage,frame,verdict,names in [('S01-DESIGN','design','CLIP','PASS',['contracts/trial-v1.json']),('S02-COMPOSE','compose','F03','PASS',['checks/composition.json','checks/alpha-order-rounding.json','composites/D.json']),('S03-LOCAL-REVIEW','frame_review','F03','REVIEW',['reviews/astra-art.json','outcome.json']),('S04-TEMPORAL-DESIGN','sequence_review','F03','FAIL',['sequences/A.json','sequences/D.json','reviews/astra-art.json'])]:
        record_event(APP,{'event_id':'R046-'+key,'round_id':'R046','actor':'root+existingAstra','action':'atk01','direction':'NE','frame':frame,'stage':stage,'execution':'DONE','verdict':verdict,'operation':'原甲核心抽層：原位0差、改序247；三格紋飾不一致暫緩替換','reason':'來源選擇、相容重播、疊序與跨格設計分開判','inputs':[prefix+'contracts/trial-v1.json'],'outputs':[prefix+n for n in names],'checks':[{'name':'partition','verdict':'PASS','source':prefix+'checks/composition.json'},{'name':'sequence_design','verdict':'FAIL','source':prefix+'reviews/astra-art.json'}]})
    from build_stage_board import build;build(APP)
    p=APP/'evidence/workflows/report-sources.json';v=read(p)
    for suffix,n in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md')]:v['sources'].append({'method':'R046'+suffix,'source_md':prefix+n})
    p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode());from build_workflow_report import build as wb;wb(APP)
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R046_OLD_CAP_CORE_EXACT_PARTITION_LOCAL_SUPPORTED_SEQUENCE_DESIGN_HELD','counts':counts,'method_after':'0.32','record':prefix+'outcome.json'},ensure_ascii=False)+'\n')
    print('R046_DOCUMENTED_SOURCE_CHOICE_SPLIT_ORDER_AND_SEQUENCE_SEPARATE')

if __name__=='__main__':main()
