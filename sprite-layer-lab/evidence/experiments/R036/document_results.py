"""Close the actual two-call phase; preserve unknown geometry and original parents."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import shutil
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text("utf-8-sig"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def text(path,value):
    with path.open("x",encoding="utf-8") as stream:stream.write(value.strip()+"\n")


def main():
    report=read(BASE/"checks/feature-report.json")
    assert report["groups"]["A"]["alignment"]=="FAIL_2D_FEATURE_ALIGNMENT"
    assert report["groups"]["B"]["alignment"]=="UNKNOWN_2D_FEATURE_ALIGNMENT"
    assert read(BASE/"contracts/hold-close-receipt.json")["remaining_image_call_budget"]==0
    save(BASE/"reviews/astra-final-review.json",{"source":"Actual existing /root/astra_art_review final result review;root transcription",
        "archive_allowed":True,"native_observations_hashes_equal_lock":True,"actual_calls":2,"remaining_budget":0,"exact_replay_outputs_verified":14,
        "A":"Reject local candidate:navy sleeve band joins originalgraybracer, independent visible defect;leftguardinterval3.023004..7.400995 FAIL",
        "B":"Keep SE/F03 local visual candidate only;leftwing/pommel supported, rightwing/cuffUNKNOWN;no productionpromotion",
        "precision":"B cuffcombinedradius3.12485>3, evenzero centererror cannot supportPASS withtheseannotations;do not shrink radii or restamp",
        "method026_scope_approved":"Research interpretation only:continuous generation may preserve visiblefingers, but verify handownership/visiblegrip/featureintervals/window joins separately; sourceoverRGBA protection is not art acceptance;bothgroups see weapon inotherrefs",
        "next":"New zero-generation singleSE/F03fullbody diagnostic, source-verified sharedBODY/pauldron/completearm/weapon;controloldwindow vsR036Bwindow. Sharedshouldergap means fixsharedsource, candidateonly gap meanslocalwindow. PreserveUNKNOWN andfalsepermissions.",
        "owner_acceptance":"NOT_REVIEWED","production_composite_allowed":False})
    save(BASE/"outcome.json",{"id":"R036-OUTCOME","status":"A_REJECTED_B_LOCAL_VISUAL_CANDIDATE_GEOMETRY_UNKNOWN",
        "method_used":"0.25","method_after":"0.26","image_calls":2,"new_raw_contact_windows":2,"independent_pose_cases":1,
        "A_geometry":"FAIL","A_visual":"FAIL_LOCAL_WINDOW_JOIN","B_geometry":"UNKNOWN","B_visual":"SUPPORTED_LOCAL_VISIBLE_GRIP_AND_JOIN",
        "visible_RIGHT_supported_candidates":2,"visible_2D_grip_supported_candidates":2,"AI_rejected_window_candidates":1,"AI_kept_local_visual_candidates":1,
        "feature_intervals":{"total":8,"supported":2,"failed":1,"unknown":5},"new_formal_layers":0,"new_final_characters":0,"new_animations":0,
        "owner_accepted":0,"production_composite_allowed":False,"old_arm_proportion":"UNKNOWN_UNCHANGED","internal_grasp_axis":"UNKNOWN",
        "limits":["n1perprimarycontext, bothsee weapon inrefs2/3","Persistentrole/reviewer andunexposedseed/model internalcontrols","WindowRGBAexact protection not wholehand anatomical or fullsprite acceptance","B2necessaryfeaturesstillUNKNOWN"],
        "journal_decision":"New actualgeneration/context/window-join evidence merits L044 draft,6actualcards",
        "next_priority":"Zero-generation oneSE/F03 fullbody control/candidate using provenance-verified sharedbody/pauldron/completeparents;only replacecontrolgripwindow withB. Locate sharedshoulderarm vs candidate-only join defects, withoutcallingoldUNKNOWN PASS."})
    text(BASE/"WORKFLOW.md","""
# R036 連續握持窗：A退回，B保留局部候選

文件ID：LAYER-R036-WORKFLOW｜2026-11-28｜狀態：2call/2raw；A退回、B幾何UNKNOWN，正式人物0。

1. 讀AGENTS、治理、METHOD0.25及R035失敗。分類上輪為PROGRESS：兩輪控制與分割揭露真缺口，43日誌、0.25及原始資料已推送920bee1；完整目標未完成。
2. 選同一SE/F03原完整arm與sword，保留原生及共同1024版本。固定96視窗[432,304,528,400)，全手／護手／柄尾在窗內，刃上緣、前臂下緣延伸是預期scene-crop，不能當完整新部件。
3. A主底只有手，B主底加同位原劍；其餘三參考相同，兩組都見到劍。記錄source-over引入的主圖像素差，不稱純層數因果。兩份taskcore相同，actualprompt/reforder/hash各自保存。
4. 沿用Luna原session做唯讀健康檢查，真turncontext為gpt-6-luna、工具image_gen__imagegen可用，舊defaultcwd已失效所以全部工具明指新D路徑。底層影像模型UNKNOWN，不由Luna名稱猜測。
5. Astra實看輸入，先標源圖四個可見2D特徵及半徑。沒有用3D骨點補不可見握軸；源點在呼叫前鎖定。後續interval固定3canonicalpx，舊比例UNKNOWN保留。
6. 48檔exactcandidate及外部測試hash由既有Astra核對，116標準測試通過。核准A/B各1call、先A後B、0retry；finalproof加審查檔共49bind。只安裝這兩額度，hold仍active，無關狀態不動。
7. A在既有Luna執行精確function-call.js。root一次載入envelope未完成exit0，尚未送MQ；改PowerShell讀同封包後首次送出，與實際turn核對。Luna也曾以cmd讀PowerShellhere-string失敗，再以one-linePython核對；這些是產圖前I/O，非image重試。
8. A一次生成1254RGBA後，先核唯一toolcode、實際packet、完整output_hint原路徑與rawSHA位元。root與Astra未看A美術前就按原條件送B，不因A外觀改案。B同樣一次，兩call均唯一映射。
9. 保存兩份原圖、gui-result、選定execution與exactpath收據，關閉兩個已用額度，剩餘0，全域hold仍active。未清理rawalpha/RGB、未改尺寸、未搜索latestartifact。
10. 兩call完成後才首次看圖。保存原生淺／深／青綠三底；用固定NN縮回96，直接四通道替換COPY的window。窗內逐像素等於候選縮回，窗外等於舊基準；不以候選alpha再當paste遮罩，無fit/位移/羽化/補環。
11. Astra先看未加新點的raw與回貼，標四特徵與native半徑，另記RIGHT、可見握持、腕口及上下跨窗材料／輪廓；觀測hash鎖住後才算誤差。兩張屈指連續，但A新增navy帶接回銀灰護臂，A退回。B灰護臂可接回，保留局部視覺候選。
12. A左翼interval下界3.023004高於3，仍FAIL、不四捨五入過關；其餘3點UNKNOWN。B左翼/柄尾兩點支持，右翼/袖口兩點UNKNOWN。B袖口合併半徑3.12485超過容差，追加精度分析但不換點／縮半徑。
13. 14分析／PNG在隔離runtime以原raw/cached觀測精確重播一致，沒有新AI或imagecall。原父arm/sword皆保留，完整人體／動畫／使用者接受均0。sharedviewer新增R036-A/B，可看原生、實際點、三底與原位回貼。
14. 既有Astra核最終數值和去留，允許0.26只採研究解讀。下一輪另立零生成同相機全身對照，確認是共同肩臂還是新window出問題；不再反覆重標無法精確的袖口中點。新主題合寫L044六卡草稿。

~~~mermaid
flowchart TD
A["同源完整手劍；固定96窗"]
B["A手only／B同位劍；其他參考相同"]
C["Astra精確預審；Luna各1call"]
D["兩原圖與完整artifact逐位核對"]
E["原位RGBA回貼；原生觀測先鎖"]
F["A材質斷接退回；B局部支持但定位未知"]
G["0.26研究規則與下一張全身對照"]
A --> B
B --> C
C --> D
D --> E
E --> F
F --> G
~~~
""".replace("~~~",chr(96)*3))
    text(BASE/"STATISTICS.md","""
# R036 統計與分母

| 項目 | 結果 | 意義 |
| --- | --- | --- |
| 實際image呼叫 | 2／2預定 | A/B各1；0重試，非兩獨立姿勢 |
| 有圖回傳／精確artifact核對 | 2／2、2／2 | 原生1254RGBA，底層image model未公開 |
| 完整新人物／動畫 | 0／0 | 新來源是2個局部scene-window，不算完整部件或人物 |
| 程式必要定位 | A FAIL；B UNKNOWN | A1pointFAIL/3UNKNOWN，B2支持/2UNKNOWN |
| 特徵interval | 2支持、1FAIL、5UNKNOWN／8 | 同一格兩候選四點；不是8個人或呼叫 |
| AI可見RIGHT與握持 | 各2／2支持 | 2D可見依據，不是真拳內深度 |
| AI跨窗接續 | A退回／B局部支持 | 新navy帶與灰甲斷接是A的獨立缺陷 |
| 正式圖層採用／使用者接受 | 0／0 | B定位未全支持，productionfalse |
| 標準測試／精確重播 | 116通過／14輸出byte相同 | 不當美術正確率 |

成功的transport不等於成功的局部修圖；若用AI可見候選計，本格保留1／2，但不是正式資產成功率。root、程式和Astra看同兩張圖，不把發現數加成獨立樣本。B袖口合併註記半徑3.12485>3，是當前資料精度限制，舊UNKNOWN不改。
""")
    text(BASE/"ASSESSMENT.md","""
# R036 改善、不足及下一步

本案例兩張共同生成的接觸窗都有連續屈指，未出現R035指腹core分割的切口。只有B前臂材料能接回原父圖；A把navy袖布畫進局部底部，原圖單看可讀但回貼產生第二布邊。兩組都看得到劍，只比較主編輯圖是否已含同位劍，n1各組不能推廣上下文普遍勝率。

B可見握持、RIGHT和灰護臂接續有AI支持，兩項定位interval支持，兩項UNKNOWN。保留這個局部候選，不升正式來源。SOURCE的舊臂長、拳內軸與掌後深度仍未知。

機械保護只保證窗內候選RGBA及窗外基準位元，不能排除窗內錯誤。原圖及完整父arm/sword未丟棄；局部可見劍可能被重畫，不能稱所有劍像素都保留。

下一步單張SE/F03全身零生成診斷：先核同相機BODY/肩甲/完整父圖的畫布與來源映射，再固定相同層序，以舊握持window為控制、B為候選。若兩圖共用肩口斷開，修共同肩臂；若只有B握持窗斷接，問題留局部。不拿B這份袖口註記反覆重標求過關。
""")
    text(BASE/"REPRODUCE.md","""
# R036 重現

python -m unittest discover -s tests -v 為標準測試入口。python sprite-layer-lab/evidence/experiments/R036/verify_replay.py 在忽略的runtime/REPLAY-R036-*隔離重跑raw分析及cached原生觀測量測，核14輸出。沒有新imagegen或新AI標點。

實際生成不是可deterministic重跑的操作：兩個原生raw、精確toolpacket、source/refhash、uniqueactualturn與full-output_hint收據才是當輪證據。所有budget已用完，禁止重送同attempt；新生成須新有界契約。
""")
    history=BASE/"history/before-authority-update";history.mkdir(parents=True)
    for name in ["METHOD.md","00_START_HERE.md","EXPERIMENT_PLAN.md"]:shutil.copyfile(APP/name,history/name)
    method_path=APP/"METHOD.md";method=method_path.read_text("utf-8").replace("版本：0.25","版本：0.26",1)
    method+="""

## 0.26 連續接觸窗與跨窗驗證（R036）

本案例兩張共同生成的局部圖都畫出連續屈指，只有B前臂材質接回原圖。兩組都看到原劍，差別限主編輯圖是否已疊入同位原劍；每組1call只支持本SE/F03案例，不把差異推成普遍成功率或固定層數優勢。

部分scene-window與完整部件、完整人物分開記。保留完整父arm/sword，刃／前臂在已聲明窗邊延伸可屬預期裁窗，但整手／護手／柄尾不可任意被裁。回貼時按原inverse固定縮回，直接替換四通道，分別驗窗內RGBA與候選一致、窗外與基準一致；候選alpha不能再當一次paste遮罩。不按輸出外框fit，不為對接移位、縮劍、羽化或偷偷還原一圈原像素。

還要看上刃兩側墨線與寬度、下前臂輪廓與材質跨窗接續。R036A雖有可讀握持，新增navy袖布接窗外銀灰甲仍退回；位元保護不等於美術成功。手別、可見握持、2D特徵interval、窗口接續、原比例及使用者接受分項保留。

觀測先鎖hash再算數值；source和candidate半徑都計入。B兩點支持、兩點UNKNOWN，袖口合併半徑3.12485超過3，這份註記即使零中心誤差也無法PASS。不得縮半徑或反覆重標把UNKNOWN變過關。這是精度不足而非直接證明畫錯；改案須另輪事前定義新可觀測資料，不回改本輪。

兩個exactcall及完整output_hint原路徑均核位元後才比較，不早挑圖改後續job。正式採用仍0，B只保留局部視覺候選；內握軸、完整臂長與新八方向動畫未驗證。來源：[流程](evidence/experiments/R036/WORKFLOW.md)、[特徵](evidence/experiments/R036/checks/feature-report.json)、[精度](evidence/experiments/R036/checks/precision-budget.json)、[原生覆核](evidence/experiments/R036/reviews/astra-final-review.json)。
"""
    method_path.write_bytes(method.encode());shutil.copyfile(method_path,BASE/"inputs/METHOD-after-0.26.snapshot.md")
    save(BASE/"checks/method-evolution.json",{"method_used":"0.25","used_sha256":sha(BASE/"inputs/METHOD-used.snapshot.md"),"method_after":"0.26","after_sha256":sha(BASE/"inputs/METHOD-after-0.26.snapshot.md"),"scope":"Research recipe/interpretation only, no formalasset adoption"})
    entry=APP/"00_START_HERE.md";content=entry.read_text("utf-8").replace("版本0.28","版本0.29",1).replace("目前方法見METHOD0.25","目前方法見METHOD0.26")
    lines=content.splitlines(keepends=True);lines.insert(4,"2026-11-28 R036真實2call／2局部接觸窗：兩張有連續握持，A新增navy袖布接縫退回；B保留局部視覺候選，2定位點支持／2UNKNOWN。METHOD0.26採跨窗RGBA保護與可見接續分開驗；0正式人物／動畫。[原生與回貼](http://127.0.0.1:8765/viewer/?v=R036#version=R036-B&direction=SE&frame=0&inspection=R036-replace) · [流程](evidence/experiments/R036/WORKFLOW.md) · [統計](evidence/experiments/R036/STATISTICS.md)。\n\n");entry.write_bytes("".join(lines).encode())
    plan=APP/"EXPERIMENT_PLAN.md";content=plan.read_text("utf-8").replace("版本：0.23","版本：0.24",1).replace("目前方法來源：[METHOD.md](METHOD.md) 0.25","目前方法來源：[METHOD.md](METHOD.md) 0.26")
    content+="\n## R036完成與下一張整人物診斷（2026-11-28）\n\n兩預定call完成並關閉額度，A退回／B局部視覺支持但定位UNKNOWN。METHOD0.26只採研究流程。下一輪零生成SE/F03全身A/B，先核既有BODY／肩甲／完整父arm、sword映射，再只換B握持窗；共用肩斷接修共用來源，B獨有斷接修局部。不反覆重標無精度的袖口中點，不以研究候選升正式來源。L044可寫新產圖及回貼結果，尚未發文。\n";plan.write_bytes(content.encode())
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    from build_stage_board import build
    prefix="evidence/experiments/R036/"
    for key,stage,verdict,outputs in [
        ("S07-FIXED-WINDOWS","register","REVIEW",["checks/diagnostic-recipes.json","previews/pre-review-fixed-window-comparison.png"]),
        ("S08-CANDIDATE-REVIEW","frame_review","UNKNOWN",["checks/feature-report.json","reviews/astra-final-review.json"]),
        ("S09-ARCHIVE","archive","UNKNOWN",["WORKFLOW.md","STATISTICS.md","outcome.json"])]:
        e={"event_id":"R036-"+key,"round_id":"R036","actor":"root+existing Astra","action":"atk01","direction":"SE","frame":"CLIP" if stage=="archive" else "F03","stage":stage,"execution":"DONE","verdict":verdict,
            "operation":"A退回；B只保留局部視覺候選，幾何及正式接受仍未知","reason":"2call已完成，分開記可見握持、pointinterval與窗口材料接續，不把字節保護當成功",
            "inputs":[prefix+"contracts/trial-v1.json",prefix+"checks/candidate-observation-lock.json"],"outputs":[prefix+name for name in outputs],
            "checks":[{"name":"candidate_alignment","verdict":"UNKNOWN","source":prefix+"checks/feature-report.json"}]}
        if stage=="archive":e["archive_scope"]="TRIAL"
        record_event(APP,e)
    data=build(APP);sources_path=APP/"evidence/workflows/report-sources.json";sources=read(sources_path)
    for suffix,name in [("","WORKFLOW.md"),("-statistics","STATISTICS.md"),("-assessment","ASSESSMENT.md")]:
        sources["sources"].append({"method":"R036"+suffix,"source_md":prefix+name})
    sources_path.write_bytes((json.dumps(sources,ensure_ascii=False,indent=2)+"\n").encode())
    from build_workflow_report import build as build_report
    build_report(APP)
    evolution=APP/"evolution.jsonl";event={"event_id":"EV-073","recorded_at_utc":datetime.now(timezone.utc).isoformat(),"type":"R036_GENERATED_CONTACT_CONTEXT_A_FAIL_B_VISUAL_SUPPORT_UNKNOWN_GEOMETRY","method_used":"0.25","method_after":"0.26","image_calls":2,"new_contact_windows":2,"new_final_frames":0,"owner_acceptance":"NOT_REVIEWED","record":prefix+"outcome.json"}
    assert not any(json.loads(line)["event_id"]=="EV-073" for line in evolution.read_text("utf-8").splitlines() if line.strip())
    with evolution.open("a",encoding="utf-8") as stream:stream.write(json.dumps(event,ensure_ascii=False)+"\n")
    print(json.dumps({"status":"R036_RESULTS_DOCUMENTED","runs":len(data["runs"]),"warnings":len(data["warnings"]),"method_after":"0.26"}))


if __name__=="__main__":main()
