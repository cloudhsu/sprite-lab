"""Retain a rejected material experiment and promote only verified controls."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,sys
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def text(path,value):
    with path.open('x',encoding='utf-8') as stream:stream.write(value.strip()+'\n')


def main():
    app=read(BASE/'checks/application.json');raw=read(BASE/'checks/raw-source-report.json');assert app['actual_changed_pixels']==1987
    review={'source':'Actual existing /root/astra_art_review final art response;root transcription','status':'REJECT_LOCAL_MATERIAL_AND_DIAGNOSTIC_SEQUENCE',
        'actually_viewed':['Actualraw','nativecandidate','light/navy/teal candidate backgrounds','threebackground orderedthreeframes','samecoordinatebladecrop'],
        'original_F02':'Retain original; not artacceptance','candidate_findings':['Discontinuous centralhighlight streaks rather than coherent clear two-face steel',
            'Lowerpolygonend x553–567,y502–514: newdarkface stopsalongdiagonal and exposes brighteroldbase, visiblepatchend',
            'Upperpolygonend x565–575,y361–371: shortbrighttrace, weakerseam thanlowerend'],
        'at512':'Lowerpatchseam lesssalient, but sharedwide/softF02 versus thin/sharpF03appearance still present',
        'next_transition':'F03→F04 samepixels bothgroups, no attributablecandidatechange there','direct_1x_motion':'UNKNOWN_ORDERED_STILLS_ONLY',
        'mechanical_controls':'Pass:1987RGBchanges within1988mask, outsideRGBA0, alpha0, sixlayerreplay0',
        'raw_fidelity':'80200outsideRGBAchanges and57813allalpha changes recorded; not fullraw preservation',
        'unchanged_unknowns':['Bladephysicalwidth','Sourceoutlineaccuracy','Handchirality','Fullarmlength','Hiddenaxis','Oldsourceacceptance'],
        'next':'Zero-generation threephasebladeprojectedwidth comparison, prelockperpendicular midslice definitions, actualoutline andsamecamera3Dedges withuncertainty; do not assume narrowerF03 iswrong',
        'root_disposition':'AdoptAIrecommendation:rejectmaterialcandidate, keeporiginal ascontrol','owner_acceptance':'NOT_REVIEWED'}
    save(BASE/'reviews/astra-final-review.json',review)
    save(BASE/'outcome.json',{'id':'R039-OUTCOME','status':'MATERIAL_CANDIDATE_REJECTED_RETAIN_ORIGINAL_F02','method_used':'0.27','method_after':'0.28',
        'image_calls':1,'transport_successes':1,'raw_images':1,'derived_material_viewing_planes':1,'derived_diagnostic_F02s':1,'diagnostic_sequences':2,'diagnostic_APNGs':2,
        'raw_preservation':{'outside_mask_RGBA_changed_pixels':80200,'all_alpha_changed_pixels':57813,'fullraw_obedience':'FAIL_REQUESTED_OUTSIDE_PRESERVATION'},
        'applied_protection':{'mask_pixels':1988,'changed_RGB_pixels':1987,'outside_mask_RGBA_changed_pixels':0,'all_alpha_changed_pixels':0,'exact_recipe_replay_changed_pixels':0},
        'AI_retained_material_candidates':0,'AI_rejected_material_candidates':1,'AI_evidence':'Nativeandorderedstills;notdirect1xmotion',
        'preflight_v1_implementation_findings':2,'preflight_v1_findings_closed_before_call':2,'standard_unit_tests':123,
        'new_formal_frames':0,'new_eightframe_direction_animations':0,'owner_accepted':0,'global_hold':'ACTIVE_BUDGET0',
        'model':{'existing_role_requested_observed':'gpt-6-luna','actual_tool':'image_gen__imagegen','backing_image_model':'UNKNOWN'},
        'journal_decision':'R038crossframeisolation plus actualR039materialfailure formsoneL045story; sixactualcards, no duplicateL044gripjoinstory',
        'next':review['next'],'goal_status':'ACTIVE_FULL_EIGHT_DIRECTION_SCOPE_UNFINISHED'})
    text(BASE/'WORKFLOW.md','''
# R039：保住幾何，刃內材質仍退回

文件ID：LAYER-R039-WORKFLOW｜2026-11-28｜狀態：真實1call／1raw；材質候選退回，原F02保留。

1. 讀R038凍結結果及ART_BRIEF0.2，保留俐落輪廓與兩階陰影目標，不為配舊柔格便模糊F03。R026全臂手劍與R027拆件曾失幾何，因此只試F02可見刀身內部材質。
2. copy14來源／hash，含原F02及六層配方、共同F03B／F04、R038115檔C001、舊失敗評估、METHOD0.27、ART_BRIEF、actors與hold。保留原完整RIGHT／source_cells鏈，不聲稱重建被手遮住的柄。
3. 沿用原Luna會話唯讀健康檢查。工具可用、hold active，最新turn_context實為gpt-6-luna；底層影像模型未公開。舊defaultcwd失效，全部工具指定APP工作目錄，不改設定或換角色。
4. Astra先看未標記原圖，鎖F02內區六點多邊形與F03B純刀身8×13材質窗。Pillow含邊界填法得1988px，source alpha241–254；基底RGBA等於最終圖，其他五層在mask alpha全0，原六層精確重播差0。
5. 生成四份實際參考：原F02、同座標白色editmask、真8×13鋼材NN放大32倍、原F02刀身／護手近景NN3倍。提示詞逐字保存，要求原1254畫布與幾何保留、僅刃內材質，0retry，1call。
6. 先實作純RGB替換，來源alpha與mask外RGBA均保留。獨立原配方在新透明畫布重組；patchPNG只供看RGB區域，不能用一般alpha-over直接蓋回而重乘alpha。標準unittest先121通過。
7. Astra精確預審v1核48bind，但抓出兩項實作問題：候選會沿用舊finalhash／readlog；整圖minAlpha1被誤判為不透明且略掉原圖區外統計。此時0call，未安裝額度。
8. 保留v1全部48bind與外部測試、source-crosswalk及原proof；不回寫歷史收據。修正為建立新候選操作欄位，父recipe只歷史引用，PNG後填真SHA／六層log；全圖透明請求符合度與mask內180門檻分開。追加解釋契約與兩個回歸case，123標準測試通過。
9. Astra複審v2的54bind與外test、四refs／mask未變，准一次。root生成55bind最終preflight，只加單job有界額度，hold仍active。write-once guard通過後，既有Luna精確執行function-call.js一次，未重試。
10. 實際turn為01a21f1f-988e-7e22-8a0f-95763828f24f，raw1254RGBA、alpha0..255，SHA219ba732225fbae42be12361c59071817652185a2956bdccfc43b30532e07f75。先核literalcode／packet、唯一完整output_hint artifact與raw逐位相等，之後才看圖與套用。關閉此額度，剩0，hold仍active。
11. 原raw未改，記mask外80200點RGBA數值變化、全圖57813點alpha變化；這不是80200個人眼缺陷，也不算整張原圖服從。mask內candidatealpha最低250，通過事前180資料支撐門檻；原alpha241–254仍原樣保留。
12. 只把模型RGB放到原基底1988內區，再用真六層透明畫布重組。實改1987RGB點，mask外RGBA0、全圖alpha0、recipe重播0、guide RGB讀0。新recipe記實際輸出SHA與這次讀層；父版舊repair／finalhash不冒充新結果。
13. 產原生三底、同一刀身裁窗及兩段同後格三格APNG。F03B/F04逐位相同，仍90/140/65ms、單次停末格。原viewer新增控制／候選，實際browser各初播重播，exactsource與舊循環核通過；時間紀錄不是人眼流暢接受。
14. Astra實看raw、候選原生與三底、三組有序靜格。中央新亮紋斷續；下端x553–567/y502–514暗面沿斜線停止，露亮舊底；上端x565–575/y361–371有較輕亮痕。512下接縫較不醒目，但兩版仍有F02寬柔／F03細銳的共同外觀差。局部與三格候選皆退回。
15. root採退回建議，原F02保留，不縮mask／羽化／補畫／追加生成。METHOD0.28只採RGB保護與實際export收據規則；不提升新圖品質或正式權限。下一輪先零生成量三格垂直刃軸的中段投影寬，含同相機3D與估邊誤差，避免把正常投影變細當風格缺陷。
16. 與R038合寫L045：有序鄰格與單次時長讓問題可定位，但範圍保護通過並不讓材質合格。文圖採真實來源及退回結果，資料／審查在evidence，文章與六PNG同層且仍草稿。

```mermaid
flowchart TD
A["同F03B/F04；F02只試刃內材質"]
B["Astra先標1988內區與8×13材質參照"]
C["v1兩實作缺陷修正；123測試／v2准1call"]
D["Luna一次raw；完整artifact核對"]
E["只取RGB，原alpha／外部保護；六層重播"]
F["Astra：端部接縫與斷亮紋，退回"]
G["下一輪先查投影寬度"]
A --> B
B --> C
C --> D
D --> E
E --> F
F --> G
```
''')
    text(BASE/'STATISTICS.md','''
# R039 統計與分母

| 項目 | 結果 | 判準與範圍 |
| --- | --- | --- |
| Image呼叫／原圖／transport成功 | 1／1／1 | 一次既有Luna；0retry，唯一artifact位元一致 |
| v1預審實作問題 | 2，呼叫前關閉2 | 不是兩次模型失敗；原48bind與外test保留 |
| 標準unittest | 123通過 | 包含RGB保護、min1語意與舊收據不繼承 |
| Raw全圖區外保留 | 未達成 | 80200點mask外RGBA差；57813點全圖alpha差，數值差非人眼缺陷數 |
| 套用mask／實際RGB改動 | 1988／1987px | 原alpha保持，候選maskalpha min250≥180 |
| 派生技術保護／重播 | 外RGBA0、alpha0、重播0 | 新透明畫布6層，guide RGB0 |
| 派生材質平面／基底／F02診斷圖 | 各1 | 不是3個獨立AI候選或正式人物 |
| APNG／邏輯曝光 | 2／6 | 兩段三格，共同後兩格，90/140/65ms |
| AI局部保留／退回 | 0／1 | 斷亮紋＋上下端接縫；同一候選的多個證據 |
| 1倍速人眼感受 | UNKNOWN | AI實看原生與有序靜格；軟體時戳另列 |
| 新正式格／八格方向動畫／作者接受 | 0／0／0 | 臂長、手別、靴、內握軸及舊來源狀態不變 |

傳輸成功、raw服從、局部技術保護、AI材質去留與作者接受各有分母，不互換。單個材質候選不估一般產圖成功率。
''')
    text(BASE/'ASSESSMENT.md','''
# R039 改善、失敗與下一步

有證據的改進是局部RGB保護與可追溯匯出：原alpha／外RGBA逐位保留，原六層在新透明畫布重播，候選hash和當次讀層不再繼承舊成品收據。模型raw區外變動另計，不因只取內區便宣稱模型全圖服從。

材質目標未達成。原本可讀的左右明暗面被加入斷續亮紋，上下多邊形端點出現新接縫；512時較不顯眼也不能升採用。這說明保護外輪廓仍可能切斷內部明暗的連續性，但一例不足以否定所有局部材質修補。

本輪只試內材質，未量刃寬或證明跨格變細錯誤。下一輪零生成，事前固定刃根到尖的中段截面，沿垂直刃軸方向分別量實圖與同相機3D兩側輪廓，包含估邊／端點誤差。先辨認投影已能解釋多少，再決定哪一格值得美術介入，不對本回圖縮mask或再抽圖。

METHOD0.28為研究規則，候選已退回，原F02仍是未正式驗收的控制。與R038合成L045新主題，保持程序證據、靜格觀測與直接動態感受分欄。新八方向動畫與作者接受仍未完成。
''')
    hist=BASE/'history/before-authority-update';hist.mkdir(parents=True)
    for name in ['METHOD.md','00_START_HERE.md','EXPERIMENT_PLAN.md']:shutil.copyfile(APP/name,hist/name)
    p=APP/'METHOD.md';value=p.read_text('utf-8');assert '版本：0.27' in value
    value=value.replace('版本：0.27','版本：0.28',1)+'''

## 0.28 內部RGB修補與真實匯出證據（R039）

局部材質試驗可先標可觀測內區，保留完整父來源，再只換固定maskRGB、保留原alpha。若用既有合成底層，要先證明mask內該層RGBA等於原成品、其餘層alpha0，最後沿原配方在新透明畫布重組。獨立patchPNG是可視平面，不等於可用一般alpha-over直接蓋回；重乘alpha會破壞原數值。

來源mask的255、原圖alpha、候選資料支撐門檻與全圖透明請求分開。R039原內區alpha241–254保留，候選maskalpha需≥180；全圖min1表示有半透明且無全透明像素，不是全不透明。無原生A或不適用畫布須退回並保留可觀測統計；全圖透明請求未達也不冒充成功。此策略不能降低新正式人物的透明要求，派生成品仍須驗原alpha與外部RGBA。

模型原圖與套用結果分開檢查、計數。R039raw有80200點mask外RGBA數值變動；只取1988內區後，派生圖實改1987RGB、外部與全alpha差0，但AI仍因斷亮紋及上下端接縫退回。範圍保護不認證內部明暗或動作，原可見輪廓完整也可能產生內部貼片感。

候選配方只帶現行操作欄位；父finalhash、舊readlog與舊局部修正是歷史來源，不得複製成新結果。輸出PNG後填真final_sha256及本次raster_reads，再驗重播。R039v1兩項缺陷在0call時被Astra擋下，48綁檔保留後修正為v2，123測試通過才准單次生成；凍結與修正不可混寫。

本輪材質候選不採用，沒有新正式圖或完整八方向驗證。刃寬、外輪廓、手別與原骨長未知不變；跨格寬度差先對同相機3D投影與實圖截面查證，不先假設變細必須補寬。來源：[流程](evidence/experiments/R039/WORKFLOW.md)、[套用](evidence/experiments/R039/checks/application.json)、[raw統計](evidence/experiments/R039/checks/raw-source-report.json)、[去留](evidence/experiments/R039/reviews/astra-final-review.json)。
'''
    p.write_bytes(value.encode());shutil.copyfile(p,BASE/'inputs/METHOD-after-0.28.snapshot.md')
    save(BASE/'checks/method-evolution.json',{'method_used':'0.27','used_sha256':sha(BASE/'inputs/METHOD-used.snapshot.md'),'method_after':'0.28','after_sha256':sha(BASE/'inputs/METHOD-after-0.28.snapshot.md'),
        'scope':'Protection/receipt research rulesonly; actualmaterialcandidate rejected'})
    p=APP/'00_START_HERE.md';value=p.read_text('utf-8').replace('版本0.31','版本0.32',1).replace('狀態R038三格單次對照／美術UNKNOWN／正式接受0','狀態R039材質候選退回／研究持續／正式接受0',1).replace('目前方法見METHOD0.27','目前方法見METHOD0.28')
    lines=value.splitlines(keepends=True);lines.insert(4,'2026-11-28 R039真實1call材質試驗：只換1988內區RGB，實改1987、外RGBA0／alpha0／6層重播0，但上下端接縫與斷亮紋遭Astra退回，原F02保留。METHOD0.28只採保護與匯出規則。[退回對照](http://127.0.0.1:8765/viewer/#version=R039-CANDIDATE&direction=SE&frame=0&inspection=R039-material) · [流程](evidence/experiments/R039/WORKFLOW.md) · [統計](evidence/experiments/R039/STATISTICS.md)。\n\n');p.write_bytes(''.join(lines).encode())
    p=APP/'EXPERIMENT_PLAN.md';value=p.read_text('utf-8').replace('版本：0.26','版本：0.27',1).replace('目前方法來源：[METHOD.md](METHOD.md) 0.27','目前方法來源：[METHOD.md](METHOD.md) 0.28')
    value+='\n## R039材質退回／下一輪投影寬度（2026-11-28）\n\n1call、0retry，55bind完整artifact核對，RGB保護通過但端部接縫退回。原F02保留，METHOD0.28只採研究保護／真export收據。下一輪零生成量三格中段垂直刃軸寬度，對同相機3D兩側輪廓與實圖估邊誤差，先驗變細是否正常投影，再選美術介入。R038+R039合寫L045，未對外發布；新八方向及使用者接受仍未達成。\n';p.write_bytes(value.encode())
    p=APP/'viewer/catalog.json';before=p.read_bytes();catalog=json.loads(before)
    with (BASE/'checks/catalog-before-final-review.json').open('xb') as stream:stream.write(before)
    for v in catalog['versions']:
        if not v['id'].startswith('R039-'):continue
        candidate=v['id'].endswith('CANDIDATE');v['status']='REJECTED_LOCAL_MATERIAL' if candidate else 'BASELINE_RETAINED_UNKNOWN'
        v['label']='R039 · '+('材質候選退回／保留失敗' if candidate else '原F02材質保留／三格控制')
        v['directions']['SE']['status']='材質候選退回／非正式成果' if candidate else '原材質控制／未正式驗收'
        for f in v['directions']['SE']['frames']:
            f['verdict']='REJECTED_END_SEAMS_HIGHLIGHT_STREAKS' if candidate and f['id']=='F02' else 'SHARED_ORIGINAL_SOURCE_UNKNOWN'
            f['note']='候選刃內上下端接縫與斷亮紋退回；原外輪廓／alpha保護不等於材質通過，1倍速感受UNKNOWN。'
    p.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    from build_stage_board import build
    prefix='evidence/experiments/R039/'
    for stage,key,verdict,outputs in [('generate','S04-RAW','REVIEW',['attempts/R039-SE-F02-BLADE-MATERIAL-A01/raw.png','checks/CANDIDATE-full-artifact-path.json']),
        ('compose','S05-APPLY','PASS',['checks/application.json','composites/F02-CANDIDATE.png','composites/F02-CANDIDATE.json']),
        ('frame_review','S06-REJECT','FAIL',['reviews/astra-final-review.json','outcome.json']),('sequence_review','S07-THREEFRAME','FAIL',['reviews/astra-final-review.json','checks/playback-browser.json']),
        ('archive','S08-ARCHIVE','FAIL',['WORKFLOW.md','STATISTICS.md'])]:
        event={'event_id':'R039-'+key,'round_id':'R039','actor':'root+existing Luna/Astra','action':'atk01','direction':'SE','frame':'CLIP' if stage=='archive' else 'F02','stage':stage,
            'execution':'DONE','verdict':verdict,'operation':'真實一次材質候選；RGB保護通過，但可見上下端接縫與斷亮紋退回','reason':'保存原圖與失敗，不以程式外部保護替代材質接受',
            'inputs':[prefix+'contracts/preflight-v1.json'],'outputs':[prefix+n for n in outputs],
            'checks':[{'name':'applied_RGBA_protection','verdict':'PASS','source':prefix+'checks/application.json'},{'name':'material_review','verdict':'FAIL','source':prefix+'reviews/astra-final-review.json'}]}
        if stage=='archive':event['archive_scope']='TRIAL'
        record_event(APP,event)
    build(APP)
    p=APP/'evidence/workflows/report-sources.json';src=read(p)
    for suffix,name in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md')]:src['sources'].append({'method':'R039'+suffix,'source_md':prefix+name})
    p.write_bytes((json.dumps(src,ensure_ascii=False,indent=2)+'\n').encode());from build_workflow_report import build as report_build
    report_build(APP)
    event={'event_id':'EV-077','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R039_MATERIAL_RGB_PROTECTED_VISUAL_REJECTED','method_used':'0.27','method_after':'0.28',
        'image_calls':1,'raws':1,'AI_rejected_material_candidates':1,'new_formal_frames':0,'owner_acceptance':'NOT_REVIEWED','record':prefix+'outcome.json'}
    p=APP/'evolution.jsonl';assert not any(json.loads(v)['event_id']=='EV-077' for v in p.read_text('utf-8').splitlines() if v.strip())
    with p.open('a',encoding='utf-8') as stream:stream.write(json.dumps(event,ensure_ascii=False)+'\n')
    print('R039_REJECTION_AND_METHOD0_28_DOCUMENTED_ORIGINAL_F02_RETAINED')


if __name__=='__main__':main()
