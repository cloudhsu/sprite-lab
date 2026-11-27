"""Integrate the actual three-frame study; no new art or eight-frame claim."""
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
    browser=read(BASE/'checks/playback-browser.json');assert all(r['timing_observation_supported'] for r in browser['traces'])
    review={'source':'Actual existing /root/astra_art_review final response;root transcription',
        'status':'THREE_FRAME_DIAGNOSTIC_RETAINED','method_0_27_scope_approved':'Same neighbors, middleonly contrast, two transitions separately, softwareclock and visual evidence separately',
        'candidateonly_extra_static_defect':'NOT_OBSERVED_IN_ORDERED_STILLS','direct1x_motion_feeling':'UNKNOWN',
        'actual_stop_times_ms_rounded':[300.7,310.6,308.6,298.4],'timer_within_predeclared_bounds':True,
        'capture_scope':'Sixsource images afterdecode; notGPUvideo or humanliveobservation',
        'visible_blade_extents_rounded_px':[196.57,220.71,219.74,168.91],'F03root_observation_delta_px':1,'combined_radius_px':8,
        'shared_style_issue':'BothF03s have narrowerbladeappearance andharderhand/bracerink thanneighbors; endpoints do not measurewidth/style',
        'candidate_retention':'B localonly; R036alignment/fullarmlength/hiddenaxis unchanged; ownerNOT_REVIEWED',
        'next':'Only F02visibleblade interior material, originalsilhouette/alpha/tip/guard/grip protected; sameF03B/F04andtiming; no automaticblur of clearF03',
        'next_basis':'ART_BRIEF0.2 clearoutline/two-toneshading; R026wholearmweapon andR027splitredraw lostgeometry, do not repeat entireframe repaint',
        'next_budget':'Separate bounded generation contract required; current R038 imagecallbudget0'}
    save(BASE/'reviews/astra-final-review.json',review)
    save(BASE/'outcome.json',{'id':'R038-OUTCOME','status':'THREE_FRAME_STILL_REVIEW_SUPPORTED_ONE_X_MOTION_UNKNOWN','method_used':'0.26','method_after':'0.27',
        'image_calls':0,'new_model_images':0,'source_pose_phases':3,'unique_source_PNGs':4,'logical_exposures':6,
        'diagnostic_sequence_versions':2,'diagnostic_APNG_files':7,'decoded_APNG_frames':21,'actual_browser_primary_captures':6,'browser_plays':4,
        'standard_node_tests_passed':4,'source_APNG_exact_regeneration':4,'candidate_only_visible_static_defects_observed':0,
        'shared_style_difference_observed':True,'subjective1x_motion':'UNKNOWN','R036_geometry':'UNKNOWN_UNCHANGED',
        'new_formal_frames':0,'new_eightframe_direction_animations':0,'owner_acceptance':'NOT_REVIEWED',
        'journal_decision':'Distinct temporal-isolation/stylefinding; combine with next bounded materialtrial forL045, no duplicateL044 localjoinstory. Publicationpending actualnextresult.',
        'next':review['next'],'goal_status':'ACTIVE_FULL_EIGHT_DIRECTION_SCOPE_UNFINISHED'})
    text(BASE/'WORKFLOW.md','''
# R038：共同鄰格，只換中間握持窗

文件ID：LAYER-R038-WORKFLOW｜2026-11-28｜狀態：零產圖、兩段三格診斷；單次播放已核，1倍速感受UNKNOWN。

1. 續輪核HEAD c774aee、AGENTS／治理／registry、METHOD0.26與R037實際結果。前輪有新2call、全身配方與L044，分類PROGRESS；八方向新正式動畫未完成。
2. 選既有SE/F02、F04作兩組完全相同鄰格，中間用R037控制／候選F03。先保存20份來源與hash、1254畫布、原pivot及90/140/65ms，固定0call、0美術重試與停止條件。
3. 上輪讀回收據寫在乾淨狀態檢查之後，續輪見它為未追蹤正式收據；原位元移到evidence/git/readbacks保留，沒有刪除或假定runtime全部忽略。原28檔遠端核對仍真。
4. Astra核20份來源與共同時長，允許零生成診斷。提醒F04約230ms開始，必須另記295ms停止事件，末格截圖本身不能證明播滿。
5. 檢視器新增明確playback_mode=once：末格曝光結束才停止，再按播放從F02開始；未指定的舊版繼續循環。用標準node --test跑4測試，核原時長、預設循環、2倍速與停止取消。
6. Node4測試實際exit0、UTF8stdout已存，Python包裝器列印勾號時因cp950失敗。讀回原結果區分測試與顯示失敗，不為此重跑；包裝器改輸出ASCII JSON摘要，保留失敗說明。
7. planned viewer變更原已寫入契約，執行前補execution-addendum綁前後程式hash、4測試及既有R037映射窗mask。原美術20來源與條件不變；不要求after程式等於before快照。
8. 生成2原生APNG、2全畫布512APNG與3背景並排APNG，全部loop1、disposal0、blend0。讀回21格RGBA與各90/140/65ms相等；7檔只是兩個診斷的不同顯示，不是7個獨立成功動作。
9. 只檢F02→F03與F03→F04，末尾回跳不評分。來源中格4078像素差異仍限原映射窗，共用鄰格逐位相同，窗外兩組時間差分相等。預乘RGBA變化量只是描述，不當動作品質分。
10. Astra先看4張未標記1254圖、三底有序全身與固定上身裁窗，標8個可見刃根／刃尖及半徑。先鎖hash才計特徵。刃根是可見刀身入護手處，不能和3Dguard點當同一骨關節評分。
11. 兩版F03刃尖相同，刃根估點差1px但半徑合計8px，不能認定真位移。兩版均未見候選獨有斷腕／脫柄／斷刃；共同F03刃面與墨線較鄰格銳利。這是有序靜格判讀，非直接1倍速觀看。
12. 實際瀏覽器各初播＋重播一次，核exactsource、三格順序、F04停止、再播F02及舊F08→F01。存6個解碼後來源擷取與時戳，實際總時長300.7/310.6/308.6/298.4ms，均在事前容差；不宣稱GPU呈現或人眼流暢已通過。
13. 同一viewer新增兩三格版本，保留各格圖層／原配方、底稿及地面參照，單次APNG可下載。隔離runtime用原export函式重建4份來源APNG逐byte相同，再核全部7檔21格時間與payload；3並排顯示板未宣稱獨立重畫。
14. Astra核最終數據並同意METHOD0.27只採研究規則。進度按F02/F03/F04個別登錄，整個atk01仍只3/8相關格，不冒充完整八格連播完成。
15. 下一輪另立F02可見刀身內部材質試驗，保外輪廓／alpha／尖／護手／握手，接相同F03B與F04。來源重繪R026/R027幾何失敗教訓保留，不先模糊新F03。跨格新發現可與材質結果合寫L045；本輪不重複L044接縫主題。

```mermaid
flowchart TD
A["同一F02與F04；只換F03窗"]
B["90/140/65ms；播一次停末格"]
C["APNG解碼／軟體播放時戳"]
D["原生有序靜格與不確定觀測"]
E["B未見新增斷接；共用風格差保留"]
F["METHOD0.27；下一輪只試刃面材質"]
A --> B
B --> C
B --> D
C --> E
D --> E
E --> F
```
''')
    text(BASE/'STATISTICS.md','''
# R038 統計與分母

| 項目 | 結果 | 分母與限制 |
| --- | --- | --- |
| 新image呼叫／新模型圖 | 0／0 | Luna本輪未呼叫，重用舊正式研究來源 |
| 相位／獨立PNG／邏輯曝光 | 3／4／6 | 兩版共用F02與F04，中間兩張F03 |
| 診斷序列／APNG檔 | 2／7 | 原生、512與三底並排顯示，不當7案例 |
| 解碼核對／原函式精確重建 | 21格／4檔 | 全7檔時間payload驗證，4來源clip重建byte相同 |
| Node標準測試 | 4通過／4 | 包裝器cp950顯示錯誤另記，不算Node測試失敗 |
| 瀏覽器播放／實際來源擷取 | 4次／6圖 | 兩初播兩重播；6圖是初播來源afterdecode，非GPU錄影 |
| 軟體實播總時長 | 300.7、310.6、308.6、298.4ms | 設定295；各曝光±35ms／總±60ms界限內 |
| AI有序靜格 | 未見B獨有斷接、共同風格差保留 | 非直接1倍速動態感受，該項UNKNOWN |
| 可見點觀測 | 8點／4張原圖 | 半徑照留，非8候選，描述端點不量刃寬 |
| 新正式格／八格方向動畫／作者接受 | 0／0／0 | R036定位、完整臂長與拳內軸UNKNOWN不變 |

沒有把時間讀回、解碼一致或窗外保護計成美術成功率。跨格差異可能包含正當動作、投影與來源畫法，須分開判讀。
''')
    text(BASE/'ASSESSMENT.md','''
# R038 改善、缺口與下一個因素

改善了對照方法：同鄰格、同時長、只換中格；單次播放排除F04回F02的人工跳轉，另記真正停止時間。這使候選新增缺陷和兩版共同缺陷可分列，不再拿「局部窗外像素沒變」宣稱整段更順。

本次有序靜格未見B獨有斷接，局部候選維持；共同F03的刃面與手臂墨線仍較鄰格銳利，1倍速人眼感受未知。端點距離沒有量刃寬，3Dguard也不等於可見blade-root，不能拿長度列表宣稱材質或解剖通過。

ART_BRIEF0.2要清楚輪廓／兩階陰影，不能為配舊柔畫法就自動模糊F03。R026整臂手劍重畫、R027拆件均曾丟幾何。下一輪先對F02可見刀身內部作有界材質試驗，固定原輪廓／alpha／尖／護手／手；兩版接同F03B、F04。若刃寬或輪廓仍最醒目，保留這次材質修正的界線，另輪再查。

研究規則更新0.27，不提升來源正式權限。新八方向64格、靴別、空手掌向、肩甲紫邊、骨長、內握軸和人工動作接受仍在未完成清單。R038新主題待與下一個材質結果合成L045，避免重複L044局部接縫故事。
''')
    text(BASE/'REPRODUCE.md','''
# R038 重現範圍

於倉庫根目錄執行 node --test tests/test_viewer_playback.mjs，測實際app.js排程前段的單次、原循環、倍速、取消；DOM與網路另由本輪實際browser收據涵蓋。

python sprite-layer-lab/evidence/experiments/R038/verify_replay.py 在忽略的runtime/REPLAY-R038-*用原APNG函式重建4來源clip，要求與已存檔byte相同；另外解碼7檔21格核duration與payload。3並排顯示板不宣稱獨立重畫。新收據保存在runtime，凍結後不可回寫本輪checks。

原始call為0。圖層來源及配方可追R016/R037；本輪只打包來源frame，不聲稱重畫了新的完整人物。瀏覽器再執行時軟體延遲可能改變，事前時長與抖動界限不可調，UNKNOWN不補成PASS。
''')
    hist=BASE/'history/before-authority-update';hist.mkdir(parents=True)
    for name in ['METHOD.md','00_START_HERE.md','EXPERIMENT_PLAN.md']:shutil.copyfile(APP/name,hist/name)
    shutil.copyfile(APP/'ART_BRIEF.md',BASE/'inputs/ART_BRIEF-used.snapshot.md')
    method_path=APP/'METHOD.md';method=method_path.read_text('utf-8');assert '版本：0.26' in method
    method=method.replace('版本：0.26','版本：0.27',1)+'''

## 0.27 共同鄰格的單次時間對照（R038）

局部窗或單格接續有支持後，先用相同的前、後格，只替換中間候選，分進入與離開兩次轉換。固定共同畫布、pivot、完整部件來源、原曝光時間與不移位政策；把候選新增問題和兩版共同肩腳、輪廓或畫法差異分開。共同缺陷不因控制也有就合格。

部分動作片段不當完整循環：R038僅F02/F03/F04，90/140/65ms，單次播完停F04，重播回F02不當自然接縫。另記末格開始與真正停止時間，最後一張截圖本身不證明總時長。未指定單次的既有八格循環不變。

APNG解碼、原時長、實際來源hash、播放器停止／重播、軟體時戳與逐格美術判讀分欄。瀏覽器解碼後來源擷取不是GPU錄影；若AI只看有序靜格，1倍速主觀流暢保持UNKNOWN。畫布外相同與影格解碼相同只支持實作，不證明動作或握持已正確。

可見端點與半徑先鎖再算；刃根到尖端是可見投影描述，不量刃寬、筆觸或真3D骨長，也不可把3Dguard和可見blade-root當相同點直接判比例。R038兩F03刃根估點差1px，半徑合計8px，不能據此聲稱位移。B維持局部候選；原定位、臂長與拳內軸UNKNOWN不變。

本輪兩版均有共同F03刃面與墨線風格差異，未因B新增斷接而退回，但沒有新正式格、完整八方向動畫或使用者接受。新介入先從較小材質因素另立契約，不為匹配舊柔來源便任意模糊ART_BRIEF要求的俐落輪廓。來源：[流程](evidence/experiments/R038/WORKFLOW.md)、[時間](evidence/experiments/R038/checks/playback-browser.json)、[可見特徵](evidence/experiments/R038/checks/visible-feature-report.json)、[覆核](evidence/experiments/R038/reviews/astra-final-review.json)。
'''
    method_path.write_bytes(method.encode());shutil.copyfile(method_path,BASE/'inputs/METHOD-after-0.27.snapshot.md')
    save(BASE/'checks/method-evolution.json',{'method_used':'0.26','used_sha256':sha(BASE/'inputs/METHOD-used.snapshot.md'),'method_after':'0.27','after_sha256':sha(BASE/'inputs/METHOD-after-0.27.snapshot.md'),
        'scope':'Temporaldiagnostic protocolonly, noartadoption'})
    entry=APP/'00_START_HERE.md';content=entry.read_text('utf-8').replace('版本0.30','版本0.31',1).replace('狀態R036局部生成／R037全身診斷／舊比例UNKNOWN／正式接受0','狀態R038三格單次對照／美術UNKNOWN／正式接受0',1).replace('目前方法見METHOD0.26','目前方法見METHOD0.27')
    lines=content.splitlines(keepends=True);lines.insert(4,'2026-11-28 R038零生成三格單次對照完成：同F02/F04只換F03，7APNG／21解碼格，4來源clip精確重建；軟體實播與逐格判讀分列，B未見獨有斷接，共同風格差與1倍速感受UNKNOWN保留。METHOD0.27只採研究規則。[單次播放](http://127.0.0.1:8765/viewer/#version=R038-CANDIDATE&direction=SE&frame=0&inspection=final) · [流程](evidence/experiments/R038/WORKFLOW.md) · [統計](evidence/experiments/R038/STATISTICS.md)。\n\n');entry.write_bytes(''.join(lines).encode())
    plan=APP/'EXPERIMENT_PLAN.md';content=plan.read_text('utf-8').replace('版本：0.25','版本：0.26',1).replace('目前方法來源：[METHOD.md](METHOD.md) 0.26','目前方法來源：[METHOD.md](METHOD.md) 0.27')
    content+='\n## R038完成與下一個刃面材質因素（2026-11-28）\n\n兩段三格有序靜格未見B新增斷接；共同F03刃面與墨線差異保留，1倍速感受UNKNOWN。單次與原循環程式皆核，METHOD0.27只採研究規則。下一輪F02只試可見刀身內部材質，外輪廓／alpha／尖／護手／握手固定，接同F03B/F04，另立有界生成契約與預審。R026/R027幾何失敗保留，不先重畫整鄰格；本主題待與材質結果合寫L045，無新已發布文章。\n';plan.write_bytes(content.encode())
    p=APP/'viewer/catalog.json';before=p.read_bytes();catalog=json.loads(before)
    with (BASE/'checks/catalog-before-final-review.json').open('xb') as stream:stream.write(before)
    for v in catalog['versions']:
        if v['id'].startswith('R038-'):
            v['status']='TEMPORAL_DIAGNOSTIC_ONE_X_UNKNOWN';v['directions']['SE']['status']='三格逐格覆核／1倍速動作感受未知'
            for f in v['directions']['SE']['frames']:
                f['verdict']='ORDERED_STILLS_NO_B_ONLY_DEFECT_ONE_X_UNKNOWN';f['note']='有序靜格未見B新增斷接；共同刃面／墨線差異保留，1倍速流暢與舊幾何UNKNOWN。'
    p.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    from build_stage_board import build
    prefix='evidence/experiments/R038/'
    event={'event_id':'R038-S01-DESIGN','round_id':'R038','actor':'root+existing Astra','action':'atk01','direction':'SE','frame':'CLIP','stage':'design','execution':'DONE','verdict':'REVIEW',
        'operation':'固定三格診斷，不當完整八格；前後同源只換F03','reason':'排除末格回跳與共有來源差異','inputs':[prefix+'contracts/trial-v1.json'],
        'outputs':[prefix+'checks/input-proof.json'],'checks':[{'name':'full_attack_acceptance','verdict':'UNKNOWN'}],'run_label':'R038／SE三格診斷，atk01完整8格仍未完成'}
    record_event(APP,event)
    for frame in ['F02','F03','F04']:
        for stage,key,files in [('register','S02',['checks/input-proof.json']),('compose','S03',['checks/clip-export.json']),('frame_review','S04',['reviews/astra-sequential-review.json']),('sequence_review','S05',['checks/playback-browser.json','reviews/astra-final-review.json'])]:
            e={**event,'event_id':'R038-'+key+'-'+frame,'frame':frame,'stage':stage,'verdict':'UNKNOWN','operation':'三格診斷範圍'+frame+'；實際播放與有序靜格分項，1倍速感受UNKNOWN',
                'outputs':[prefix+n for n in files],'checks':[{'name':'single_pass_software_playback','verdict':'PASS','source':prefix+'checks/playback-browser.json'},{'name':'motion_art_acceptance','verdict':'UNKNOWN'}]}
            e['diagnostic_window_frame_ids']=['F02','F03','F04'];record_event(APP,e)
    e={**event,'event_id':'R038-S06-ARCHIVE','stage':'archive','frame':'CLIP','archive_scope':'TRIAL','verdict':'UNKNOWN',
        'operation':'保留兩段三格診斷；完整atk01未驗收，無新正式來源','outputs':[prefix+'WORKFLOW.md',prefix+'outcome.json']};record_event(APP,e)
    build(APP)
    p=APP/'evidence/workflows/report-sources.json';src=read(p)
    for suffix,name in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md')]:src['sources'].append({'method':'R038'+suffix,'source_md':prefix+name})
    p.write_bytes((json.dumps(src,ensure_ascii=False,indent=2)+'\n').encode());from build_workflow_report import build as report_build
    report_build(APP)
    event={'event_id':'EV-076','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R038_SHARED_NEIGHBOR_ONCE_TEMPORAL_DIAGNOSTIC','method_used':'0.26','method_after':'0.27',
        'image_calls':0,'diagnostic_sequences':2,'new_formal_frames':0,'owner_acceptance':'NOT_REVIEWED','record':prefix+'outcome.json'}
    p=APP/'evolution.jsonl';assert not any(json.loads(v)['event_id']=='EV-076' for v in p.read_text('utf-8').splitlines() if v.strip())
    with p.open('a',encoding='utf-8') as stream:stream.write(json.dumps(event,ensure_ascii=False)+'\n')
    print('R038_RESULTS_AND_METHOD_0_27_DOCUMENTED_PARTIAL_THREE_OF_EIGHT_PROGRESS')


if __name__=='__main__':main()
