"""Retain the complete NW policy with per-phase exception and explicit limits."""
from datetime import datetime,timezone
import json,shutil,sys
from prepare import BASE,APP,read,save,sha

def text(p,s):
    with p.open('x',encoding='utf8') as f:f.write(s.strip()+'\n')

def main():
    comp=read(BASE/'checks/composition.json');assert comp['candidate_layer_placements']==37
    save(BASE/'reviews/astra-art.json',{'source':'Actual existing /root/astra_art_review final response, root transcription','status':'RETAIN_NW_EIGHT_PHASE_CAP_POLICY_CANDIDATE','actual_views':'6all-threebackgroundshoulderboards and2ordered512wholebodyboards; actualalpha warningpoints reread','observed':'All7uniquephases same narrowergraycap/darkrim/lowerfold; F02–04raisedarmjoinscontinuous; F05–06 hair/collaroccludesfarinneredge; no newcutcap/cutsleeve/floatingcap observed.','alpha_flags':{'F01':10,'F05':13,'F06':9,'F07':7,'F08':10},'alpha_flag_interpretation':'Allflagpoints connectoutside lowalphabackground; F05/F06 retractupper/outside arc tosmalleroldcap;F07flagsatshouldertop. No newhair/collarinnerend orlowercap/sleeveroot backgroundgapobserved.','transition':'F06→F07→F08changeswithpose butsamefoldfamily, no returnto brightnewcap; F07exactR049E withnotip;F08exactF01','remaining':'Commonshortpurpleedgeandsteppedink, particularlydarkbackgroundcloseups','live1x':'UNKNOWN_ORDERED_STILLS_ONLY','configured_duration_ms':745,'owner_review':{'status':'NOT_REVIEWED'}})
    counts={'image_calls':0,'new_raws':0,'new_source_raster_layers':0,'reused_R049_derived_layers':2,'direction_policy_candidates':1,'control_logical_exposures':8,'candidate_logical_exposures':8,'unique_PNG_contents_per_group':7,'PNG_exports':16,'PNG_unique_contents':14,'control_layer_placements':44,'candidate_layer_placements':37,'candidate_layer_counts':[4,5,5,5,4,4,6,4],'source_RGBA_value_edits':0,'source_xy_edits':0,'APNG_files':4,'exact_APNG_decoded_exposures':32,'configured_total_ms':745,'F08_F01_samepose_configured_ms':180,'high192_to_low16_flagged_exposures':5,'flagged_unique_poses':4,'AI_direction_policy_reviewed':1,'AI_unique_phases_reviewed':7,'AI_supported_direction_candidates':1,'owner_cases_reviewed':0,'owner_accepted_directions':0,'formal_accepted_animations':0}
    save(BASE/'outcome.json',{'status':'RETAIN_FULL_NW_POLICY_CANDIDATE_WITH_LIMITS','method_used':'0.35','method_after':'0.36','counts':counts,'improvement':'R048fullNWtopoffblocker fixedwithfrozenR049EonlyatF07; allphaseoldcapfamilyremovesbrightnewcapreturn, fullsurvivingorderpreflightand3backgroundorderedreview supportjoins.','scope':'OneNWdirectionpolicy8exposures/7unique,not8newgenerationattempts. R049localE reused,notsecondindependentlocalcandidate.','not_fixed_count':'Candidate4/5/6layers perphase; sourceownership andocclusion decide, notnumberoflayers','remaining':['Originalpurpleedge/steppedink','Oldhand/boots/gripaxis/hiddenlimbproportionunknowns','Actual3DclothdepthUNKNOWN','Live1xsubjectivemotionUNKNOWN','Otherdirectionpolicy/full64integrationpending','AuthorNOT_REVIEWED'],'roles':{'root':'Preregister111sources,perphasepolicy/Ereuse,exactexports/APNG/browser,replays/docs/viewer','Astra':'Existingreadonlyallphase fullstackpreflight and3backgroundorderedvisualreview','Luna':'Existingrole notinvoked;0newimagecalls','backing_image_model':'UNKNOWN_NO_NEW_CALL'},'journal':'L053 combineR049directdepth/ordertrace withR050fullNWresult as one newstory, notduplicateoldpartitiontutorial','next':'R051freeze8direction64diagnostic integration:NE R047,NW R050,other6originalR016untilownphaseevidence. 312layerplacements expectedfromactualtopology, notall64artaccepted.','owner_review':{'status':'NOT_REVIEWED'}})
    text(BASE/'WORKFLOW.md','''# R050：完整NW沿用舊甲，第七格保留獨立疊序

文件ID：LAYER-R050-WF｜2026-11-28｜NW完整方向肩甲候選保留；作者尚未驗收。使用METHOD0.35，方法後0.36。

| 步驟 | 實際操作與證據 | 改善／不足 |
| --- | --- | --- |
| 1 接局部結果 | R049凍結73檔，E移過front去尖角有三底支持；R048停止整向的記錄不回寫。 | 局部放行不是全向放行，另立新契約。 |
| 2 固定全相位 | 111來源hash，原NW各格自己BODY/手臂、相機、座標和時長；只有F07沿凍結E，其他各撤自己的新甲。 | 不複製F07mask；八格層數4/5/5/5/4/4/6/4，依相位而定。 |
| 3 原Astra查完整存留序 | 原角色逐格記憶體累加全部層，七姿勢／F08回用，核袖根、髮領、F05回縮及F06→7→8。 | 不只看BODY有甲；F07與E全RGBA相同後才准一次整向輸出。 |
| 4 透明畫布輸出 | 原CONTROL、POLICY各8曝光，1254透明畫布與原pivot；F07逐byte等R049E，其他逐格等原配方撤指定新甲。 | 0新生成／0新來源圖層，重用R049兩張原值衍生層，不當新增兩次產圖。 |
| 5 全像素與部件保護 | 每格差分限頂甲支撐或F07核心相交；實算全部都在頂甲支撐內。下身rows850..1254逐RGBA不變。 | 不能以不變認證原左右鞋／接地；原完整臂、手、劍與未知骨長保留。 |
| 6 alpha警示逐點看 | F01/05/06/07/08警示10/13/9/7/10，F08重用F01；保存mask和原始差分。 | 原Astra讀回均接外部低alpha背景，屬頂／外弧退回舊甲，沒見髮領內端或袖根新透底縫；不從flag0/非0自動去留。 |
| 7 三底全序列 | 六張肩窗、兩張512全身；七姿勢同款窄灰甲與暗邊下折線，F07藍尖角不重現。 | 原短紫邊與階梯墨線保留；同家族靜格不等於一倍速美術通過。 |
| 8 首尾與時間 | F08直接copyF01；每組8曝光7內容，原90/90/140/65/65/95/110/90ms，共745。4APNG32曝光逐格解碼相同。 | F08→下輪F01同姿勢180ms是既有配置。軟體播放時間另測，不冒充主觀live觀感。 |
| 9 同一viewer | 兩NW完整方向版本，逐格／連播、每格4–6層與原3D參考、實際配方。 | 原R016全64不替換；R047 NE候選仍可選。 |
| 10 重播封存與日誌 | 重播16PNG與4APNG，核R049與R048凍結、原64、hold。擬與R049整為L053一篇新主題。 | 不把一格修正視作全方向固定規則。後續R051條件整合8方向64格；作者尚未驗收。 |

```mermaid
flowchart TD
A["R048阻擋／R049 F07局部E"] --> B["NW八相位111來源新契約"]
B --> C["各格舊甲／只有F07原值核心改序"]
C --> D["原Astra逐相位完整存留層預審"]
D --> E["16PNG／四到六層／F07精確沿E"]
E --> F["三底甲族與外弧警示逐點看"]
F --> G["745ms與首尾回用／32曝光解碼"]
G --> H["NW完整候選保留／作者尚未驗收"]
H --> I["R051八向整合／擬L053合寫新發現"]
```
''')
    text(BASE/'STATISTICS.md','''# R050 統計分母

一個NW方向政策候選；111輸入是來源證據，不是111樣本。0模型呼叫、0raw、0新來源圖層，重用R049兩個原值衍生層。F07使用同一張已驗E，不當另一個獨立局部候選。

CONTROL與POLICY各8邏輯曝光、7不同PNG內容；共16PNG、14內容。原44貼放，候選37；候選層數4/5/5/5/4/4/6/4。不是固定越少越好，也不從零呼叫推算金錢或工時成功率。

逐格RGBA差1774/1762/1762/1765/1418/1397/1829/1774；包含成品alpha變動。源RGBA值和xy編輯0，F07只重用既有核心歸層／改序。每格頂層支撐外0差，下身850行起RGBA不變；這不是掌足／接地通過。

高alpha192降到低16警示5次曝光、4個不同姿勢（F08同F01），點數10/13/9/7/10。原Astra看實圖與外部低alpha連通，判為頂／外側輪廓縮回；沒有把flag0當美術通過。來源與像素變動數不是人眼缺陷個數。

4APNG為2組×原生/512包裝，32個曝光解碼逐RGBA相同。每段745ms，原非等速8時長保留；首尾同姿勢跨週期配置180ms。軟體callback時間另列，不證明GPU逐幀或主觀一倍速流暢。

Astra覆核1個西北向候選，涵蓋全部7個獨特姿勢及F08回用，支持肩甲家族與可見接合，原紫邊仍在。作者檢視0、接受方向0，正式接受動畫0。其餘六原方向與NE候選待後續完整八向條件整合，不宣稱全64人體已過。
''')
    text(BASE/'ASSESSMENT.md','''# R050 改善與後續

R048的整向撤甲停在F07；R049用原值核心分開跨袖座與front，找到局部可用E。本輪沒有把這個mask貼八次，而是每格選自己的舊甲，僅F07保留已驗例外。原Astra完整存留層預審與六張三底／兩張全身有序圖，支持NW七姿勢同一款窄灰甲，F07尖角未回來，F06→7→8及首尾無亮甲單格跳回。

本NW政策4–6層，37貼放只是該組實際結果。5個曝光的alpha警示都落在外輪廓退回舊甲，AI沒見新內接縫，但不是α拓撲自動證明人體正確。原短紫邊與墨線階梯仍可見，原掌足／握持／隱蔽骨長不變，真實衣甲3D與一倍速品質未知，作者尚未驗收。

下一步R051另外固定八方向64格的條件整合：NE沿R047、NW沿R050、其他六方向保留原R016。先逐相位驗來源、變更範圍、固定錨點與時長，跨方向風格和已知缺陷另列。原327貼放若只替這兩向，預期312，但必須從實際配方重算。八向診斷集合不等於八向正式接受。
''')
    p=APP/'METHOD.md';s=p.read_text('utf8');assert '版本：0.35' in s;s=s.replace('版本：0.35','版本：0.36',1);s+='''\n## 0.36 完整方向可有經驗證的相位疊序例外（R050）

方向政策固定的是每相位來源責任與可見遮擋，不是固定層數或每格同序。R050 NW各用自己原BODY甲，只有F07沿R049E，先疊右臂前景分片，再疊已確認的銀面核心，使核心在重疊處覆住袖布；其他存留來源原序不動。完整存留疊序逐相位預審後才輸出，不能複製F07mask給其他姿勢。

本NW4/5/5/5/4/4/6/4層、37貼放，三底有序靜格支持同款甲族與可見接合。F07逐byte沿E；F08逐byte回用F01，原745ms與跨週期同姿勢180ms保留。原來源值不編輯不表示最終alpha不變；外弧縮回與內接縫警示要逐點辨識。

一方向政策、邏輯曝光、不同PNG、重用局部候選、APNG包裝和模型呼叫分開計。NE與NW的條件改善可供八向整合，但其他方向仍用各自證據；共同紫邊／掌足等限制與作者尚未驗收不得被方向技術通過覆蓋。[流程](evidence/experiments/R050/WORKFLOW.md) · [統計](evidence/experiments/R050/STATISTICS.md)。\n''';p.write_bytes(s.encode());shutil.copyfile(p,BASE/'inputs/METHOD-after-0.36.md')
    p=APP/'00_START_HERE.md';s=p.read_text('utf8').replace('版本0.41','版本0.42',1).replace('狀態R049 NW/F07局部疊序候選／正式接受0','狀態R050 NW八格肩甲候選／正式接受0',1);lines=s.splitlines(keepends=True);lines.insert(4,'2026-11-28 R050：NW完整8曝光，逐相位沿舊甲，只F07沿R049E；4–6層、37貼放，三底有序圖支持甲族與接合，原紫邊保留，作者尚未驗收。[完整NW候選](http://127.0.0.1:8765/viewer/#version=R050-POLICY&direction=NW&frame=0&inspection=final) · [流程](evidence/experiments/R050/WORKFLOW.md)。\n\n');p.write_bytes(''.join(lines).encode())
    p=APP/'EXPERIMENT_PLAN.md';s=p.read_text('utf8').replace('版本：0.36','版本：0.37',1).replace('[METHOD.md](METHOD.md) 0.35','[METHOD.md](METHOD.md) 0.36');s+='\n## R050完整NW候選／R051八向64格條件整合\n\nNW全相位舊甲政策與F07 E例外得到三底有序靜格支持，原745ms／首尾回用保留。下一輪新契約整合NE R047、NW R050及其餘六原方向；從實際配方驗312貼放預期、64曝光／56不同內容、錨點／位移與各向疊序，原已知掌足／握持及live品質未知不當全過。\n';p.write_bytes(s.encode())
    sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    prefix='evidence/experiments/R050/';manifest={'path':prefix+'checks/sequence-stage-manifest.json','kind':'SEQUENCE_MANIFEST'};coverage=[f'F{i:02}' for i in range(1,9)]
    for key,stage,verdict,outputs,whole in [('S01-DESIGN','design','PASS',[prefix+'contracts/trial-v1.json',prefix+'reviews/astra-preflight.json'],False),('S02-COMPOSE','compose','PASS',[manifest,prefix+'checks/composition.json'],True),('S03-FRAME-REVIEW','frame_review','REVIEW',[manifest,prefix+'reviews/astra-art.json'],True),('S04-SEQUENCE-REVIEW','sequence_review','REVIEW',[manifest,prefix+'checks/animation-export.json',prefix+'reviews/astra-art.json'],True)]:
        e={'event_id':'R050-'+key,'round_id':'R050','actor':'root+existingAstra','action':'atk01','direction':'NW','frame':'CLIP','stage':stage,'execution':'DONE','verdict':verdict,'operation':'NW每相位沿舊甲，F07沿已驗E；4–6層，完整八曝光745ms，作者尚未驗收','reason':'完整存留層與局部例外逐相位核可，非固定5層或一格mask複製八次','inputs':[prefix+'contracts/trial-v1.json'],'outputs':outputs,'checks':[{'name':'sequence_playback','verdict':'PASS','source':prefix+'checks/animation-export.json'},{'name':'art_scope','verdict':'REVIEW','source':prefix+'reviews/astra-art.json'}]}
        if whole:e['frame_coverage']=coverage
        record_event(APP,e)
    from build_stage_board import build;build(APP)
    p=APP/'evidence/workflows/report-sources.json';v=read(p)
    for suffix,n in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md')]:v['sources'].append({'method':'R050'+suffix,'source_md':prefix+n})
    p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());from build_workflow_report import build as wb;wb(APP)
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R050_FULL_NW_PHASE_CONDITIONAL_SOURCE_POLICY_SUPPORTED','method_after':'0.36','counts':counts,'record':prefix+'outcome.json'},ensure_ascii=False)+'\n')
    print('R050_DOCUMENTED_NW8_CANDIDATE_METHOD0.36')

if __name__=='__main__':main()
