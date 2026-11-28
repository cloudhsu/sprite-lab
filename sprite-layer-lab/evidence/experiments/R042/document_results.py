"""Record actual one-call source rejection and verified cleanplate/native gates."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def text(p,v):
    with p.open('x',encoding='utf-8') as f:f.write(v.strip()+'\n')
def main():
    raw=read(BASE/'checks/raw-source-report.json');review=read(BASE/'reviews/astra-source.json');assert not raw['format_and_extent_supported'] and not review['source_application_supported']
    assert not (BASE/'composites/F02-CANDIDATE.png').exists()
    counts={'image_calls':1,'raw_images':1,'transport_successes':1,'automatic_retries':0,'canonical_full_source_planes':1,'source_images_checked':1,'program_alert_images':1,'AI_source_rejected_images':1,'AI_2D_finish_supported_images':1,'new_candidate_composites':0,'new_direction_animations':0,'new_formal_frames':0,'owner_reviewed':0,'owner_accepted':0,'preflight_v1_implementation_findings':1,'preflight_findings_closed_before_call':1,'standard_suite_v1':138,'standard_suite_v2':139,'direct_round_controls_v2':8,'clearance_diagnostic_composites':2,'clearance_reinserted_RGBA_changes':0,'old_support_pixels':6927,'replacement_slot_pixels':9767,'native_nonroot_significant_outside_pixels':2630,'canonical_nonroot_significant_outside_pixels':2630,'significant_root_occlusion_pixels':408,'low_alpha_outside_pixels':1106}
    save(BASE/'outcome.json',{'id':'R042-OUTCOME','status':'REJECTED_FULL_BLADE_SOURCE_GEOMETRY_NO_APPLICATION','method_used':'0.29','method_after':'0.30',**counts,'source_locations':{'base':[551,615],'tip':[576,337],'base_delta_px':review['base_nominal_distance_px'],'tip_delta_px':2,'base_limit_px':8,'tip_limit_px':10,'source_axis_px':review['source_visible_axis_px'],'old_axis_px':review['old_visible_axis_px']},'counts_limit':'Program+AI refer sameoneimage. Native+canonical2630 refer same1254canvaspixels, not5260defects or2failedimages.','partial_supported':'OriginalBODYcleanplate/restoration andexactoldblade reinsert; fullisolated2Dsourcecomplete, twofacefinishsupported butgeometryrejects','unknowns':['Original3pxguardseam mixedAAidentity','Oldhand/boot/hiddenaxis/anatomyacceptance','Underlyingimagemodelnotexposed','Candidateguardjoin/threeframeflow NOT_RUN because source refused'],'actual_role_model':'gpt-6-luna','backing_image_model':'UNKNOWN','hold':'ACTIVE_R042_BUDGET0','next':review['next'],'journal':'L048 newactualcleanplate/nativegates/source-lengthfailure story, not fullattackdeliverable','goal_status':'ACTIVE_FULL_EIGHT_DIRECTION_SCOPE_UNFINISHED'})
    text(BASE/'WORKFLOW.md','''
# R042：先還原原圖層，再看完整刀刃

文件ID：LAYER-R042-WORKFLOW｜2026-11-28｜實際1call／1raw；來源幾何退回，未套用。METHOD0.29→0.30。

1. 讀AGENTS、Lab規範、registry、METHOD0.29、R041結果與作者歷史回饋。R041同預定姿勢比較支持下一輪固定F03B，試F02整片可見刃之外緣＋明暗；不是只修局部材質，也不硬套另一格14.183px寬。
2. copy30來源／hash，含完整RIGHT、原三層及現六層的真正圖、配方、原BODY、F03B／F04、相機mesh、原觀測、鋼材片、METHOD／ART_BRIEF／actors／hold。原R015父圖集與來源鏈仍在凍結資料，完整父部件不裁短。
3. 原三層與現六層各自逐點重播差0。先從原三層省略RIGHT-back/front，取得真正BODY清底，不從烘焙人物逆推alpha、不猜補頭髮。預先ROI探索發現舊刃在front、back為0；此探索不是遮罩核准。
4. Astra實看原生人物、完整RIGHT、前後片與BODY，給上段ROI、根部ROI及護手暗線。舊尖的低alpha從y330出現，不能只按肉眼尖點337開始清。根部混色像素仍未知，採保留原3px接縫帶的替代。
5. 依五個暗線點分段、端段外推，再向刃側上移3px。舊α>0支撐6927px；新區兩側最多6px、最後12px漸收，排除原本可見BODY。slot9767px，原back及現其餘五層在此alpha0，原基線與現成圖在此相同。
6. 做清底、原刃回放、允許區三種同窗圖。BODY＋原front回放整張RGBA差0。Astra確認舊尖／長墨邊消失、白髮尖回復、護手兩翼／高光／握手連續。原接縫仍有銀色短痕與暗起伏，保留並列未知，候選後查台階／雙線／缺口。
7. 複用既有Luna會話做唯讀健康檢查，實際turn_context為gpt-6-luna；image_gen可用，底層影像模型未暴露。舊defaultcwd失效，工具明定APP，不改角色／設定。
8. 固定4refs：全F02座標主圖、同畫布白slot、F03真8×13鋼材32倍、原F02刀／護手4倍近景。要求透明blade-only整張1254畫布，保留根尖位置，外緣＋兩面明暗共同重畫，原guard／grip不產。完整raw保存，原3px接縫以下只做既定遮擋。
9. 建立純三平面合成：原圖slot外、原BODY在slot內、新blade在slot內。若alpha0隱藏RGB不能用正常alpha-over精確重播，直接拒絕，不做未記錄的輸出補丁。第一版7項直接控制、全套138通過，76綁檔待審。
10. 清底收據後曾追加來源範圍helper。舊核心按收據hash精確補存，原rgba／split_slot／canonical_source不變，現核心原刃回放仍0；append沿革，不回寫舊收據。
11. Astra精確預審v1實看4refs／字面prompt／wrapper／守衛，抓出一個漏洞：2508原圖的越界單像素可能在先縮到1254時消失。此時0call／未安裝額度。這是實作問題，不是一次模型失敗。
12. 以crosswalk保留原76bind及舊外test：4改檔存history，其餘未改來源沿用同hash。加原生範圍檢查，把固定mask依像素中心映回native，逐原生α≥40檢查，再查canonical。新增2508(0,0)不透明點回歸，原圖未改；全套139／本輪8通過。refs／prompt／mask／門檻／預算不變，v2追加解釋。
13. Astra核v2的82bind與外test、讀回v1歷史，准既有Luna一次、零retry。root加review為83bind，只安裝單job，globalhold仍active。write-once dispatch後原會話原樣執行wrapper。
14. 實際turn01a21f8c-095a-7b53-9d66-dc8b5c364487，raw1254RGBA、alpha0..255，SHAb0c11ae9cc4728e4edd143017d03166cb80aca062b4f39a9c54b1368e02e9046。先核字面code／packet及唯一完整output_hint artifact逐位相等，再看圖。R042額度關0，其他hold位元保留。
15. 原生與canonical各2630個α≥40像素在非root允許區外；原生已是1254，兩套數值為同一批像素，不是兩份失敗。408在刻意root遮擋區，1106低alpha區外另記。拒絕套用，不用slot裁掉多出的來源。
16. Astra獨立看raw及淺／深藍／青綠三底。尖[576,337]r2距舊尖2px，刃根[551,615]r2距舊護手入口82.389px，超過8px門檻；來源軸279.122px、原可見軸196.573px。根部特徵語意與guard入口不同，但本來就要求貼合，不作3D物理長度還原。
17. 部分造型支持：完整單刃、兩明暗面和兩墨邊清楚，未見額外手／guard／柄／地面或明顯連續色暈。但完整來源幾何失敗，guard接合與三格播放未進入，不因裁後可能好看而升採用。
18. 原檢視器展示R042-SOURCE完整未採用raw、清底／slot／回放；只有一格，不新增動畫。原F02及原三格留存。METHOD0.30只採清底與原生全像素守衛，不宣稱本輪產出可用人物。
19. 下一輪另立契約，只把ref4重複近景換成原生同畫布單刃幾何導引，令根部終止邊可讀；前三refs／slot／定位門檻維持。來源不縮短、slot不放寬，影響僅做小樣本局部判讀。此案尚未執行。
20. 實際清底成功、預審漏洞修正與來源長刃退回合寫L048；文圖採真實來源，完整父圖、原raw、失敗、mask／coords／配方及每步紀錄留存。完整atk01新八方向及作者接受仍未完成。

```mermaid
flowchart TD
A["原三層／現六層回放0"] --> B["BODY真清底；原刃回放0，3px未知帶保留"]
B --> C["v1原生縮圖漏檢，0call先修"]
C --> D["139測試；v2准一次，83bind"]
D --> E["Luna1raw；artifact逐位核對／關額度"]
E --> F["2630越界；刃根偏82px，完整來源退回"]
F --> G["不套用；下一輪單刃同畫布guide待做"]
```
''')
    text(BASE/'STATISTICS.md','# R042 統計與分母\n\n|項目|數值|\n|---|---|\n'+'\n'.join('|'+k+'|'+str(v)+'|' for k,v in counts.items())+'\n\n傳輸成功1不等於可用來源1。程式警報1與AI退回1指同一張raw，不相加作兩次模型失敗；2630是同一1254圖的像素支撐紀錄，不是2630個人眼缺陷。清底兩圖、canonical一平面、30來源copy不是新增AI候選。139是全套，8為本輪直接控制；v1/2是實作預審演化，0call時修。')
    text(BASE/'ASSESSMENT.md','''
# R042 改善、缺口及下一步

已改善的步驟是原層清底與來源完整性保護。原三層能還原白髮／透明背景，再放原刀全圖差0；不是在烘焙人物上蓋新細刃。刃根混色無法分清時保留3px未知帶，沒有把未知描成通過。

原生範圍守衛修正了可重現漏洞：2508原圖越界點可能先被NN丟掉，現先查原圖全像素。這張raw恰為1254，兩套都報2630，因此不是靠v2修正才發現本張長刃；回歸只證明跨尺寸守衛的必要性，不提升一般美術成功率。

生成定位仍不足。模型畫出完整、清楚兩面steel，尖端接近，但根部低82px，來源軸279px對原197px。若用slot直接截到舊護手，可能掩蓋來源多出的長度，違反先保留完整部件再遮擋的目的。這次拒絕套用，沒有guard接合或新三格可驗。

下一輪只換第4份參考的內容與對應角色說明，從重複放大近景改同1254原座標單刃幾何guide，讓下緣終止位置可讀；其餘3refs、slot與定位門檻留原值。新guide只能作輸入，不能進人物輸出。這是待執行假設，不能從本輪推導guide一定有效。原F02保留，作者接受與新方法八方向未完成。
''')
    # Actual raw and original are shown at one fixed crop/scale; nothing is shortened to fit.
    raw_image=Image.open(BASE/'attempts/R042-SE-F02-VISIBLE-BLADE-A01/raw.png').convert('RGBA');control=Image.open(BASE/'inputs/F02-original1254.png').convert('RGBA');crop=(510,315,625,640);font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',20)
    pair=Image.new('RGBA',(760,1085),'#007f7f');d=ImageDraw.Draw(pair)
    for i,(title,image) in enumerate([('原F02／護手入口533',control),('完整模型刀刃／根615',raw_image)]):
        bg=Image.new('RGBA',image.size,'#007f7f');bg.alpha_composite(image);z=bg.crop(crop).resize((345,975),Image.Resampling.NEAREST);pair.alpha_composite(z,(20+i*380,70));d.text((20+i*380,20),title,font=font,fill='white');yy=70+(533-crop[1])*3;d.line((20+i*380,yy,365+i*380,yy),fill='#ffc453',width=2)
    pair.save(BASE/'previews/full-source-length-pair.png')
    hist=BASE/'history/before-authority-update';hist.mkdir(parents=True)
    for n in ['METHOD.md','00_START_HERE.md','EXPERIMENT_PLAN.md']:shutil.copyfile(APP/n,hist/n)
    p=APP/'METHOD.md';s=p.read_text('utf-8');assert '版本：0.29' in s;s=s.replace('版本：0.29','版本：0.30',1)+'''

## 0.30 先還原原層，再驗完整來源（R042）

移除舊部件前，先證明原父圖層能提供被遮住的BODY／背景；在核可範圍清除、原部件放回後須逐位還原。不能只蓋一片較細新刃在烘焙舊刀之上，也不從合成alpha猜補髮絲。各方向／相位須重新核層序；R042只證明F02刃位於BODY前，不能全方向照用。

根部混色無法歸屬時可明列保留窄接縫帶；完整原父部件與新raw仍保留。新來源須先驗全部位置／比例與可見端點，再遮擋。R042完整刀刃根偏82px，雖有清楚兩面steel仍退回；不得用遮罩裁到guard把多餘長度藏起來。

範圍檢查須先查原生像素，再查合成座標。固定mask映回native時記像素中心映射、閾值與遮擋例外，原raw不改；不能先做有損縮圖，讓越界點消失。R042v1在0call時被2508→1254單點反例擋下，76綁檔與舊test保留；v2先native再canonical、139全套／8直接控制通過才准一次。實際raw1254兩套同報2630，不當兩次獨立失敗。

候選用新透明畫布及當次來源hash／readlog重組，原BODY像素與slot外RGBA保護。alpha0隱藏RGB若無法由既有alpha-over配方精確表示便拒絕，不能輸出後偷偷補數值。來源模型、傳輸、完整性、風格、幾何、AI去留與使用者接受分欄。R042來源未套用，沒有新正式格／動畫；來源：[流程](evidence/experiments/R042/WORKFLOW.md)、[清底](evidence/experiments/R042/checks/clearance-proof.json)、[原生報告](evidence/experiments/R042/checks/raw-source-report.json)、[退回](evidence/experiments/R042/reviews/astra-source.json)。
''';p.write_bytes(s.encode());shutil.copyfile(p,BASE/'inputs/METHOD-after-0.30.snapshot.md')
    p=APP/'00_START_HERE.md';s=p.read_text('utf-8').replace('版本0.34','版本0.35',1);lines=s.splitlines(keepends=True);lines.insert(4,'2026-11-28 R042實際1call：清底／原刃回放RGBA差0；新刀尖近原位，但刃根偏82px、2630顯著越界，完整來源退回，未裁短貼回。METHOD0.30採原層還原與原生檢查。[完整來源](http://127.0.0.1:8765/viewer/#version=R042-SOURCE&direction=SE&frame=0&inspection=final) · [流程](evidence/experiments/R042/WORKFLOW.md) · [統計](evidence/experiments/R042/STATISTICS.md)。\n\n');p.write_bytes(''.join(lines).encode())
    p=APP/'EXPERIMENT_PLAN.md';s=p.read_text('utf-8').replace('版本：0.29','版本：0.30',1).replace('目前方法來源：[METHOD.md](METHOD.md) 0.29','目前方法來源：[METHOD.md](METHOD.md) 0.30');s+='\n## R042來源未套用／下一輪單刃guide\n\n1call、139全套/8直接控制，清底與回放0；長刃根偏82px、2630同畫布越界，拒絕套用。下一輪僅把第4份重複近景換原生1254同座標單刃幾何guide及角色說明，其他refs/slot/定位門檻維持，獨立預審後才呼叫。不得縮來源或放寬slot掩蓋錯長。新方法八方向及作者接受仍未完成。\n';p.write_bytes(s.encode())
    p=APP/'viewer/catalog.json';catalog=read(p);save(BASE/'checks/catalog-before-source-review.json',catalog)
    v=next(v for v in catalog['versions'] if v['id']=='R042-SOURCE');v['status']='REJECTED_SOURCE_GEOMETRY';v['label']='R042 · 完整刀刃來源退回／未套用';v['directions']['SE']['status']='刃根偏82px／來源幾何退回'
    f=v['directions']['SE']['frames'][0];f['verdict']='REJECTED_BASE_LOCATION_AND_EXTENT';f['note']='單一刀身與兩面steel可辨，但刃根偏82px、2630顯著越界。原F02保留；沒有裁短來源或產出新合成。';f['diagnostics'].append({'id':'R042-length','label':'完整來源／原F02同窗比較','image':'../evidence/experiments/R042/previews/full-source-length-pair.png'});f['sources'].extend({'label':n,'path':'../evidence/experiments/R042/'+n} for n in ['reviews/astra-source.json','outcome.json']);p.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    prefix='evidence/experiments/R042/'
    for key,stage,frame,outs in [('S06-AI-REJECT','frame_review','F02',['reviews/astra-source.json','outcome.json']),('S07-ARCHIVE','archive','CLIP',['WORKFLOW.md','STATISTICS.md','outcome.json'])]:
        e={'event_id':'R042-'+key,'round_id':'R042','actor':'root+existingAstra','action':'atk01','direction':'SE','frame':frame,'stage':stage,'execution':'DONE','verdict':'FAIL','operation':'完整來源幾何退回，原BODY清底／回放可重現；不套用長刃','reason':'來源完整長度先驗，不能靠遮擋把錯長度藏入護手','inputs':[prefix+'contracts/preflight-v1.json'],'outputs':[prefix+n for n in outs],'checks':[{'name':'source_geometry','verdict':'FAIL','source':prefix+'reviews/astra-source.json'},{'name':'clearance_roundtrip','verdict':'PASS','source':prefix+'checks/clearance-proof.json'}]}
        if stage=='archive':e['archive_scope']='TRIAL'
        record_event(APP,e)
    from build_stage_board import build;build(APP)
    p=APP/'evidence/workflows/report-sources.json';src=read(p)
    for suffix,n in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md')]:src['sources'].append({'method':'R042'+suffix,'source_md':prefix+n})
    p.write_bytes((json.dumps(src,ensure_ascii=False,indent=2)+'\n').encode());from build_workflow_report import build as workflow_build;workflow_build(APP)
    p=APP/'evolution.jsonl';assert not any(json.loads(v)['event_id']=='EV-083' for v in p.read_text('utf-8').splitlines() if v.strip())
    with p.open('a',encoding='utf-8') as out:out.write(json.dumps({'event_id':'EV-083','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R042_ORIGINAL_STACK_RESTORATION_NATIVE_GATE_FIXED_SOURCE_LENGTH_REJECTED','method_used':'0.29','method_after':'0.30',**counts,'record':prefix+'outcome.json'},ensure_ascii=False)+'\n')
    print(json.dumps({'status':'R042_REJECTION_DOCUMENTED','method_after':'0.30','source_images_rejected':1,'new_composites':0}))
if __name__=='__main__':main()
