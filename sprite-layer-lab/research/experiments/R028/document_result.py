"""Record actual local improvement with unknowns retained, no production adoption."""
from pathlib import Path
import collections
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    report=read(BASE/"checks/geometry-report.json");groups=report["groups"]
    assert groups["A"]["scale_verdict"]=="FAIL_SOURCE_SCALE" and groups["B"]["scale_verdict"]=="UNKNOWN_SOURCE_SCALE"
    calls=0
    for group,row in groups.items():
        job=BASE/"attempts"/f"R028-SE-F03-WEAPON-{group}-A01"
        receipt=read(job/"selected-execution-evidence.json");assert receipt["actual_image_calls"]==1 and receipt["raw_sha256"]==sha(job/"raw.png")
        calls+=receipt["actual_image_calls"]
    counts=collections.Counter(v["verdict"] for row in groups.values() for v in row["lengths"].values())
    assert counts=={"FAIL":1,"UNKNOWN_THRESHOLD_OVERLAP":1,"PASS_PROXY_INTERVAL_ONLY":2,"NOT_APPLICABLE_SINGLE_SOURCE":4}
    outcome={"id":"R028-OUTCOME","status":"COMPLETED_LOCAL_IMPROVEMENT_NOT_ADOPTED","method_used":"0.22","action":"atk01","direction":"SE","frame":"F03",
        "image_calls":calls,"raw_images":2,"automatic_retries":0,"no_image_calls":0,"source_candidates":2,"per_group_calls":{"A":1,"B":1},
        "source_scale_fail":1,"source_scale_unknown":1,"source_scale_proxy_pass":0,
        "applicable_length_fields":4,"length_field_counts":dict(counts),"program_problem_image_alerts":2,
        "program_confirmed_fail_images":1,"program_unknown_images":1,"AI_source_not_approved_images":2,"AI_confirmed_scale_fail_images":1,"AI_scale_unknown_images":1,
        "shared_evidence_warning":"Program measurements use the same AI points; same two sources, not four independent failures. Unknown is neither confirmed failure nor success.",
        "AI_2D_finish_supported":2,"AI_complete_source_supported":2,"extra_parts_visible":0,"hand_not_applicable":2,"AI_hand_unknown":0,
        "source_followup_technical_support_excluding_trial_permission":sum(all(v for k,v in row["source_evidence_gate"]["gates"].items() if k!="source_review_explicit") for row in groups.values()),
        "diagnostic_permission_limit":"This trial explicitly does not perform hand/weapon assembly; false source_review_explicit is not itself a geometry failure. Nonpermission scale/position/axis checks also lack support.",
        "new_input_masks":1,"new_output_masks":0,"diagnostic_composites":0,"new_final_character_frames":0,"new_animations":0,
        "owner_reviewed":0,"owner_accepted":0,"owner_acceptance":"NOT_REVIEWED",
        "local_result":"B nominal hilt/pommel-center closer than A; hilt estimated intervals overlap; Bblade is less close, both blade proxy intervals pass. B hilt/pommel location UNKNOWN, axes not certified.",
        "paired_values":{g:{"hilt":r["lengths"]["pommel_guard"],"blade":r["lengths"]["guard_tip"],"pommel_location":r["locations"]["pommel"],"axis_bound":r["source_evidence_gate"]["axis_proxy_bound"],"secondary_boundary":r["secondary_material_boundary"]} for g,r in groups.items()},
        "selection":"REJECT_A_HOLD_B_UNRESOLVED_NO_PRODUCTION_DEFAULT","model_info":{"configured_role_model":"gpt-6-luna","provider_returned_model":None,"backing_image_model":None},
        "journal_assessment":"DEFER_NEW_POST: R028 completes the exact pending cap hypothesis described in L039; preserve full result now, combine with next guide-presentation study if a distinct sharing topic forms. L039 draft/owner edits and all publication records unchanged.",
        "next_priority":"PROPOSAL_NOT_RUN: tight guide-only viewport for completeWEAPON, using explicit-cap guide as exploratory common input; fresh fullcanvas control, same canonical criteria and predeclared inverse. Whole sword must remain visible; cropped neutral context disclosed, other material refs unchanged. No raw bbox fit or scale repair.",
        "limits":["n1each, persistent role, not blinded or independent","Local cap changes color and silhouette jointly","Estimated radii not statistical confidence intervals","No source adoption or new eight-direction validation; old64frames remain baseline","Alpha statistics/three-background display do not certify transparent edge quality"]}
    save(BASE/"outcome.json",outcome)
    files={
        "STATISTICS.md":"""# R028統計與分母

新控制A與明確端帽B各1call，合計2次產圖、2張原生RGBA、0重試／無圖呼叫。兩張是同一SE/F03武器來源的兩個候選，不是人物格或動畫；A尺度FAIL，B尺度UNKNOWN，0來源尺度代理通過。不能寫成兩張已確認比例失敗，也不能把B未知改成成功。

| 項目 | 結果 | 分母／判準 |
| --- | --- | --- |
| 模型呼叫完成 | 2 | 單一實際工具呼叫／exact artifact逐一映射；不等於美術成功 |
| 來源尺度 | FAIL1、UNKNOWN1、PASS0 | 2張來源；原±15%長度門檻及估點半徑 |
| 適用長度欄 | FAIL1、UNKNOWN1、代理區間PASS2 | 4欄；共享端點，非四個獨立案例 |
| 不適用長度欄 | 4 | 兩張各缺2種手臂量；不是UNKNOWN |
| 程式問題警示影像 | 2 | 其中確定FAIL1、未知1；同次AI標點，非獨立新觀察 |
| AI未支持採用影像 | 2 | 確認尺度FAIL1、尺度未知1；不與程式2相加 |
| 手別 | 不適用2、未知0 | 純武器沒有手，無左右手通過數 |
| 完整部件／2D完成度 | 各2有支持 | 獨立於比例與軸線；不是人物驗收 |
| 新輸出mask／診斷合成 | 0／0 | 本輪不試手劍；必要幾何證據亦未支持 |
| 新正式人物／動畫／使用者檢視／接受 | 全0 | 既有64格不計本輪驗證 |

共同canonical1024：A柄長56.45〔51.55–61.34〕FAIL，B49.92〔45.02–54.82〕UNKNOWN，原許可33.92–45.89；兩估點區間相交。端帽中心位置誤差A18.24±2.45 FAIL，B12.06±2.45 UNKNOWN，位置門檻12px。B估值較近，不足推斷統計顯著或普遍改善。

刃長A184.79、B191.15、目標186.21；兩個估點區間都在原±15%容差內，B並未比A更接近。軸線三點中央偏距A0.52、B0.05，但條件式保守上界5.23／4.78都未認證3px；不是已證明彎劍。近護手側材質交界距原柄尾目標10.72／5.24，只作次要診斷，不代替端帽中心。

新差異mask1張與cap-only RGBA1張屬輸入證據，非正式輸出mask。原圖皆1254² RGBA、要求1024²，未更動像素。實際角色配置gpt-6-luna；底層影像模型／provider回報UNKNOWN。透明邊尚未因alpha統計自動通過。
""",
        "ASSESSMENT.md":"""# R028改善、不足與接續

明確端帽的局部改動，在這一對回圖讓柄長與端帽中心的名目誤差較小。A柄長確定FAIL，B估點區間跨門檻而未知；兩區間重疊，刃長B沒有更接近。不能稱兩張全失敗、B通過、已證明原因或端帽成為生產預設。完整原圖與原判準保留。

已改善：同mesh／相機只加140個局部投影像素，完整武器沒有被手裁掉；帽中心、朝護手側材質接縫及最外緣明確分開，原生標點、估點半徑、呼叫和來源可追溯。派送前靜態檢查修正舊關閉錨點，新增8項標準保護測試，全74項通過；2call完成後關閉本輪allowance、hold仍active。

不足：B柄長和位置仍未知，兩軸3px上界皆未獲認證；沒有新可採用來源、mask、手劍接觸或人物動畫。source_evidence_gate裡的診斷許可布林在本輪按範圍為false，這個政策限制本身不是比例缺陷；即使排除此布林，必要尺度／位置／軸線仍未全有支持。程式使用AI同次標點，不能當獨立人體真值。

停止在本輪微調端帽尺寸／顏色／位置，避免用事後參數修到過關。下一個高價值候選是完整武器的導引局部視窗：R025僅試過完整臂手劍704方窗，現在已分出完整武器來源，且端帽有明確語意，可另輪預定更緊的導引視窗，提高短柄在輸入中的可讀性與回圖標點解析度。新全畫布控制對照新局部視窗，兩者核心姿勢、物件與canonical容差不變；裁窗只讀導引、不讀回圖，完整武器alpha須全保留，灰身體參考若局部裁切須明說。輸出按原定視窗逆映射，不依raw bbox重新縮放。這是PROPOSAL_NOT_RUN，另凍結精確ROI／prompt坐標／refs和既有Astra preflight；不能保證一定改善。

日誌暫不另湊一篇：L039已列此端帽待測假設，R028完整結果先進研究檢視器與紀錄，和下一個導引呈現實驗一起評估是否形成有新內容的L040。L039與作者手改稿、39篇現行文圖、01–06兩平台發布狀態不更動。其他手臂比例、肩甲接合、鞋別與跨格問題保留；本輪未完成新方法八方向驗證。
""",
        "REPRODUCE.md":"""# R028儲存來源重播

另建忽略的runtime/REPLAY-R028-*，依原實驗相對路徑複製dispatch.py、analyze_sources.py、measure_weapons.py、contracts/trial-v1.json、observation-addendum-v1.json，兩張原生raw、astra-A/B-observations.json、01-A/B-target1024.png。量測wrapper以BASE.parent/R027讀取兩份凍結函式，因此隔離布局須同時在REPLAY根建立R027/measure_parts.py及check_assembly_eligibility.py，R028放同層子目錄；不得指回可寫的正式來源。

建立checks／previews後執行analyze_sources.py及measure_weapons.py，比對raw-pixel-report、geometry-report、兩份三底／兩份共座標窗／guide-and-source-cap-pair七個輸出hash，原檔不得寫入。重播使用相同原圖和同次AI點位，不能重現模型隨機性、獨立判手或新人物採用。同一Python／Pillow／numpy／Windows字型環境要求位元相等，不宣稱跨平台hermetic build。
"""}
    for name,text in files.items():
        with (BASE/name).open("x",encoding="utf-8") as stream:stream.write(text)
    workflow=BASE/"WORKFLOW.md";history=BASE/"history/before-result";history.mkdir(parents=True)
    (history/"WORKFLOW-v1.md").write_bytes(workflow.read_bytes())
    text=workflow.read_text("utf-8").replace("版本1","版本2",1).replace("PREPARED_PENDING_EXACT_PREFLIGHT","COMPLETED_LOCAL_IMPROVEMENT_NOT_ADOPTED",1)
    start=text.index("5. 派送程式");end=text.index("\n```mermaid",start)
    text=text[:start]+"""5. 既有Astra核對46檔候選清單與兩實際packet後放行，加入review成47個bound檔。各1call、0重試、同一Luna；派送前74項標準測試通過，舊關閉錨點修正已留歷史。root只安裝兩個hash allowance，hold維持active。
6. A的唯一工具事件／腳本hash／實際參數／exact artifact／raw完成映射後才送B；root在B訊息送出後才看A。兩次實際turn配置都是gpt-6-luna，底層模型UNKNOWN。兩原圖皆1254RGBA，未改尺寸／alpha；映射完成後本輪額度關閉，剩餘0，其他hold原位元組保留。
7. Astra原生觀測P／G／T和近護手側接縫，root按舊門檻重算。A柄長FAIL、B柄長UNKNOWN；B端帽中心誤差較近仍跨位置容差，兩軸上界皆未認證3px。B不是PASS，亦未證明確定FAIL；次要接縫不替代P，手別兩張皆不適用。完成度及完整性有支持，不代替幾何。
8. 保存原圖三底、固定canonical顯示、真實端點圈及量測，在同一viewer選A／B；0新輸出mask／試組／人物／動畫。關閉本輪局部調帽，局部視窗只是下一輪待測，詳見ASSESSMENT。與下一輪合評L040，L039及既有39篇文圖／發布狀態保留。來源最終覆核、隔離重播與Git交付依當次實際收據記錄，未預填成功。
"""+text[end:]
    text=text.replace("已改善：端帽中心／材質交界／最外緣的語意分開；仍不足：尚未產圖，不能宣稱模型更守比例。","已改善：端帽中心／材質交界／最外緣分開，B名目局部誤差較小；仍不足：柄長／位置未知、軸未認證，未形成新可採用來源。")
    workflow.write_text(text,encoding="utf-8")
    registry=APP/"evidence/workflows/report-sources.json";data=read(registry)
    for label,name in [("statistics","STATISTICS.md"),("assessment","ASSESSMENT.md"),("reproduce","REPRODUCE.md")]:
        data["sources"].append({"method":"R028-"+label,"source_md":"evidence/experiments/R028/"+name})
    registry.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode())
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    common={"round_id":"R028","actor":"root+existing Luna/Astra","action":"atk01","direction":"SE","frame":"F03"}
    for event,stage,execution,verdict,operation,names in [
        ("S03-RAW-MAPPED","generate","DONE","REVIEW","Retain two exact native artifacts, close consumed allowances",["contracts/hold-close-receipt.json","checks/raw-pixel-report.json"]),
        ("S04-PRIMARY-ENDPOINT-REVIEW","frame_review","DONE","REVIEW","Keep A known failure and B unresolved intervals distinct",["checks/geometry-report.json","STATISTICS.md","outcome.json"]),
        ("S05-NO-COMPOSITION","compose","STOPPED","NOT_APPLICABLE","Preserve unadopted weapon sources without hand assembly",["ASSESSMENT.md","WORKFLOW.md"])]:
        record_event(APP,{**common,"event_id":"R028-"+event,"stage":stage,"execution":execution,"verdict":verdict,"operation":operation,
            "reason":"B nominal local improvement is not a pass; cap/seam points and uncertainty remain explicit","inputs":["evidence/experiments/R028/contracts/trial-v1.json"],
            "outputs":["evidence/experiments/R028/"+n for n in names],"checks":[{"name":"new_final_frames","verdict":"NOT_RUN","value":0}]})
    print(json.dumps({"calls":calls,"scaleFAIL":1,"scaleUNKNOWN":1,"new_final_frames":0,"new_posts":0}))


if __name__=="__main__":main()
