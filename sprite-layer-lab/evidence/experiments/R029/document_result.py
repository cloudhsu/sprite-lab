"""Document one supported weapon proxy source without claiming final sprite art."""
from pathlib import Path
import collections
import hashlib
import json
import shutil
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
    assert groups["A"]["scale_verdict"]=="UNKNOWN_SOURCE_SCALE"
    assert groups["B"]["scale_verdict"]=="PASS_PROXY_LENGTHS_ONLY" and groups["B"]["technical_support_excluding_trial_permission"]
    counts=collections.Counter(v["verdict"] for row in groups.values() for v in row["lengths"].values())
    assert counts=={"NOT_APPLICABLE_SINGLE_SOURCE":4,"UNKNOWN_THRESHOLD_OVERLAP":1,"PASS_PROXY_INTERVAL_ONLY":3}
    for g,row in groups.items():
        job=BASE/"attempts"/f"R029-SE-F03-WEAPON-{g}-A01"
        assert read(job/"selected-execution-evidence.json")["actual_image_calls"]==1
        assert read(BASE/"checks"/(g+"-full-artifact-path.json"))["raw_sha256"]==sha(job/"raw.png")
    outcome={"id":"R029-OUTCOME","status":"COMPLETED_ONE_SOURCE_SUPPORTED_FOR_FOLLOWUP","method_used":"0.22","action":"atk01","direction":"SE","frame":"F03",
        "fixed_case_count":1,"component_source_candidates":2,"image_calls":2,"raw_images":2,"automatic_retries":0,"no_image_calls":0,
        "source_scale_fail":0,"source_scale_unknown":1,"source_scale_proxy_pass":1,"technical_source_checks_supported":1,
        "applicable_length_fields":4,"length_field_counts":dict(counts),"program_problem_image_alerts":1,"program_confirmed_fail_images":0,"program_unknown_images":1,
        "AI_source_geometry_supported":1,"AI_source_geometry_unknown":1,"AI_confirmed_scale_fail":0,"AI_2D_line_flat_cel_supported":2,"AI_complete_sources_supported":2,
        "hand_not_applicable":2,"AI_hand_unknown":0,"extra_parts_visible":0,"AI_reviewed_source_edge_views":1,
        "alpha_edge_scope":"B normal light/navy/teal and three enlarged left-blade regions; no visible continuous halo supported there, not all frames or all pixels certified",
        "shared_observation_warning":"Program uses same AI points; do not add program and AI counts as independent observations",
        "candidate_B":"RETAIN_EXACT_RAW_AND_FIXED_MAP_FOR_FOLLOWUP_SOURCE_TESTS; no immediate assembly/production permission",
        "production_framing_default_adopted":False,"new_output_masks":0,"diagnostic_composites":0,"new_final_character_frames":0,"new_animations":0,
        "owner_reviewed":0,"owner_accepted":0,"owner_acceptance":"NOT_REVIEWED","source_result_from_review":{g:r["source_verdict_from_review"] for g,r in groups.items()},
        "paired_values":{g:{"hilt":r["lengths"]["pommel_guard"],"blade":r["lengths"]["guard_tip"],"locations":r["locations"],"axis":r["source_evidence_gate"]["axis_proxy_bound"]} for g,r in groups.items()},
        "axis_interpretation":"Bcenter distance0.48 slightly larger than A0.42; B passes conditional bound because canonical radial uncertainty is smaller, not proof of straighter drawing",
        "selection":"A_UNRESOLVED_B_PROXY_SUPPORTED_CANDIDATE_NOT_FINAL_ART",
        "model_info":{"configured_role_model":"gpt-6-luna","provider_returned_model":None,"backing_image_model":None},
        "journal_assessment":"WRITE_L040_WITH_R028: a complete weapon proxy source now supported, after cap-only partial result; distinguish geometry/observability/visible-alpha evidence and final assembly; no repeated general zoom claim",
        "next_priority":"NOT_RUN: continuous ARM_HAND guide-only fixed close viewport vs fresh fullcanvas control; keep whole limb and actual right-hand evidence, do not reuse overlong R027arm or assume hand/weapon contact; establish exact independent preflight",
        "limits":["n1each, same persistent role not blinded/independent","Framing changes object occupancy, sampling and cropped body context jointly","No new 3D mesh detail from NN enlargement","B leather detail simplified, cross-layer/cross-frame style not tested","Source proxy support not hand contact, shoulder connection, anatomical reach, final character or8direction acceptance"]}
    save(BASE/"outcome.json",outcome)
    texts={
        "STATISTICS.md":"""# R029統計與分母

同一SE/F03完整武器，新A全畫布、新B固定352近景各1call，2次實際產圖／2張原生來源／0重試／0無圖呼叫。B必要幾何代理、完整性與2D樣式有支持，保留待後續來源驗證；A尺度未知。沒有手劍試組、正式人物、動畫或使用者美術接受。

| 項目 | 結果 | 分母及限制 |
| --- | --- | --- |
| 呼叫完成／原圖 | 2／2 | 四參考exact packet、完整output_hint路徑及原檔／raw hash核對 |
| 來源尺度代理 | PASS1、UNKNOWN1、FAIL0 | 兩張來源；不是兩個人物格 |
| 適用長度欄 | 代理PASS3、UNKNOWN1、FAIL0 | 四欄共享P／G／T，不是四個獨立案例 |
| 不適用長度欄 | 4 | 兩來源均無手臂，非未知或失敗 |
| 必要來源技術支持 | 1 | B；排除本試驗不許可試組的布林，其他必要條件均有支持 |
| 程式影像警示／AI未解幾何影像 | 各1 | 同一A的未知，不相加為2個獨立失敗 |
| 手別 | 不適用2、未知0 | 純武器沒有左右手通過數 |
| 2D線稿色塊／完整性 | 各2有支持 | 不當成跨格畫風或使用者接受 |
| 透明邊覆核 | B一張 | 三底正常縮覽＋三段原生左刃放大，範圍外不推論 |
| 新輸出mask／試組／人物／動畫 | 全0 | 來源候選不自動進正式合成 |
| 使用者檢視／接受 | 0／0 | NOT_REVIEWED |

canonical1024：A柄長48.54〔43.64–53.44〕UNKNOWN；B41.05〔38.81–43.30〕在允許33.92–45.89內。刃長A188.76、B186.28，目標186.21，兩者估點區間均通過。端帽位置誤差A11.43±2.45仍跨12px；B1.40±1.12、護手0.40±1.12、尖端0.26±0.56，皆在12px內。

軸中央偏距A0.42、B0.48；條件式保守上界A5.15未認證，B2.62在3px內。B不代表畫得更直，較小canonical估點半徑是上界改善的一部分。B原生P／G半徑實為4px（A3px），按352／1254換回仍較小；不以固定半徑或改門檻製造通過。這是三代理點的條件上界，不是整把劍剛性、統計信賴或3D證明。

B兩個原生示例的RGB純藍／純白而alpha只有1／255，在三底合成對該底色每通道最多改變1。只示範可見貢獻，不能用兩像素認證整體邊緣，更不需為隱藏RGB刪輪廓。原RGBA未改；alpha-sample-contribution.json保存實際數值。

R028＋R029合計4call／4武器來源：尺度FAIL1、UNKNOWN2、代理PASS1；必要來源技術支持1，正式人物／動畫／使用者接受仍0。這是逐輪描述，不是四個獨立案例或一般成功率。模型配置gpt-6-luna，影像底層模型UNKNOWN；兩張實際回1254² RGBA（要求1024²），原生像素保留。
""",
        "ASSESSMENT.md":"""# R029改善、不足與接續

B一張完整武器的原判準代理檢查有支持：柄長41.05對39.90、刃長186.28對186.21，P／G／T及衍生握點位置均在原12px內，三點軸線保守上界2.62在3px內。A柄長及端帽位置仍跨門檻未知。保留B原圖、固定視窗映射和所有觀測作後續來源候選，不列正式人物或普遍生產預設。

改善不只靠「看起來大」。先由導引選固定352窗，完整武器2852alpha像素全保留，灰身體25.27%保留明說；各自原生標點再逆映射，兩組用同canonical門檻。B名目柄長／位置較近，且標點在原畫布中的不確定性較小。軸中央偏距B反略大，不能說更直；上界認證的一部分來自觀測解析度。取樣／占比／上下文共同變更，n1各不能分離貢獻或估一般成功率。

透明邊另外看：Astra在B三底縮覽及三段原生刃緣未見連續白／彩暈。原生兩示例RGB看似純藍／白，alpha只有1，實際合成每通道對底色最多改變1，無需因此刪alpha或清掉正常刀面。此為本來源與所看區域／底色的支持，不是全方向保證。B皮革細節較簡略，跨部件與跨格畫風尚待實圖比對。

追溯也補強：原bound capture只比實際輸出中檔名，Astra要求送B前核完整output_hint來源路徑。追加唯讀verify_exact_artifact.py，以同turn／call唯一事件的結構化hint核完整路徑和原檔／raw bytes；四項標準負測及舊真實格式檢查通過，A／B本輪皆另核對。未改已bound封包或重送。root在B送出後才看A，兩次額度用盡後close，hold保持active。

仍不足：沒有手臂、手掌或實際握持可供驗證，不能推右手正確或肩臂已接合；三點代理不是全刃剛性與生物學真值；沒有新人物、動畫或使用者美術接受。所有來源旗標、原圖和限制保留。

下一輪優先回到連續ARM_HAND來源：從完整臂手導引事前決定固定局部視窗，對照新全畫布控制，保持整條臂手、原投影比例及真實右手觀測，不用R027過長來源、也不先把劍移進拳頭。必要來源支持後，才另預審實際零變換握持／遮擋與肩甲接合診斷。NOT_RUN，另凍結ROI／prompt／判準／預算，既有Astra預審；舊64格與其他動作規劃保留。

本輪與R028足以形成L040：從端帽局部未知，到一張完整武器代理檢查有支持；把生成／量測解析度／透明可見性與正式採用分開。日誌維持草稿，一TXT＋六張真實對照PNG同層；既有39篇文圖及發布狀態不改。
""",
        "REPRODUCE.md":"""# R029儲存來源重播

另建忽略runtime/REPLAY-R029-*，保留APP/evidence/experiments/R029形狀；複製dispatch.py、measurement_core.py、analyze_sources.py、measure_weapons.py、presentation.py、contracts/trial-v1.json與observation-addendum-v1.json、兩raw／astra-A/B-observations、01-A/B-target1024.png。在同層R027放凍結check_assembly_eligibility.py，供wrapper驗軸與位置；不指回可寫正式來源。

建立checks／previews與隔離viewer/catalog.json空fixture，執行三程式，核raw-pixel-report、geometry-report、guide-and-source-viewports、A/B三底、共同裁窗與兩張實際點圖共9輸出hash。fixture catalog只讓標點渲染程式隔離執行，不當真實網頁結果；正式viewer另驗。原始實驗不寫入、0新imagecall，來源生成隨機性與AI判讀未重現或獨立重測。

同本機Python／Pillow／numpy／Windows字型要求位元相等。固定inverse由contract取得，不從bbox推倍率；所有點和半徑只換算一次。原生圖與canonical顯示分開，後者不是新的生成或正式人物。
"""}
    for name,text in texts.items():
        with (BASE/name).open("x",encoding="utf-8") as stream:stream.write(text)
    method=APP/"METHOD.md";assert sha(method)=="e4d6de44c9f78140b3eb81d9baea503895c152c7dc1b1ee82e2f836b807950da"
    shutil.copyfile(method,BASE/"inputs/METHOD-used.snapshot.md")
    save(BASE/"checks/method-snapshot-receipt.json",{"status":"POSTCALL_SNAPSHOT_MATCHES_PRECALL_BOUND_HASH","sha256":sha(method),"path":"inputs/METHOD-used.snapshot.md","method_used":"0.22","not_claimed":"Snapshot physically existed before calls"})
    p=BASE/"WORKFLOW.md";h=BASE/"history/before-result";h.mkdir(parents=True);(h/"WORKFLOW-v1.md").write_bytes(p.read_bytes())
    text=p.read_text("utf-8").replace("版本1","版本2",1).replace("PREPARED_PENDING_EXACT_PREFLIGHT","COMPLETED_ONE_SOURCE_SUPPORTED_FOR_FOLLOWUP",1)
    start=text.index("6. 程式沿");end=text.index("\n```mermaid",start)
    text=text[:start]+"""6. 既有Astra核47檔候選與兩actualpacket放行，加入review成48個bound檔；81標準測試通過。Astra另指出capture只核檔名，root追加唯讀完整hint路徑驗證及四項負測，未改原bound程式／封包。A完整路徑與原檔／raw SHA吻合後才派B，Astra亦獨立讀檔確認；B完成後同樣核對。
7. 同一Luna先A後B各一次、0重試。root在B送出後才看A，沒有依A改B。兩張均1254RGBA，原生像素保留，實際配置gpt-6-luna、底層模型UNKNOWN。兩額度映射後關閉、hold仍active、其餘舊bytes保留。
8. 原生觀測按各自fixed inverse回同canonical；A柄長與P位置UNKNOWN，B兩長度／必要位置／軸上界有支持。原生P/G半徑B4px換回1.12，A3px換回2.45；沒有更改容差。B軸中央偏距非較小，上界認證也含觀測誤差較小。透明邊另看三底及三段原生區，兩alpha1示例貢獻最多1；不因此修圖。
9. 來源原圖／固定映射／白十字target和彩圈實際點都保留在同viewer。B只進後續來源候選，0輸出mask／試組／人物／動畫／使用者接受。與R028寫L040草稿；手臂局部視窗、實際接觸及八方向仍NOT_RUN，不能用純武器通過推整格完成。覆核、重播、保存與Git交付依實際收據追加。
"""+text[end:]
    text=text.replace("已改善：變換單一權威、原生尺寸核對、完整短柄較易閱讀；仍不足：尚未產圖，不宣稱更正確。","已改善：一張完整武器必要幾何代理有支持、原生尺寸與完整產物路徑可核對；仍不足：僅單一來源、無手劍接觸或人物驗證。")
    p.write_text(text,encoding="utf-8")
    registry=APP/"evidence/workflows/report-sources.json";data=read(registry)
    for label,name in [("statistics","STATISTICS.md"),("assessment","ASSESSMENT.md"),("reproduce","REPRODUCE.md")]:data["sources"].append({"method":"R029-"+label,"source_md":"evidence/experiments/R029/"+name})
    registry.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode())
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    common={"round_id":"R029","actor":"root+existing Luna/Astra","action":"atk01","direction":"SE","frame":"F03"}
    for eid,stage,execution,verdict,operation,names in [
        ("S04-BOTH-RAW-MAPPED","generate","DONE","REVIEW","Retain two exact full-source paths and close consumed allowances",["checks/B-full-artifact-path.json","contracts/hold-close-receipt.json"]),
        ("S05-SOURCE-GEOMETRY","frame_review","DONE","REVIEW","Retain B supported geometry proxies and A unresolved intervals",["checks/geometry-report.json","outcome.json","STATISTICS.md"]),
        ("S06-NO-CHARACTER-ASSEMBLY","compose","STOPPED","NOT_APPLICABLE","Keep one weapon source for followup without claiming hand or character assembly",["ASSESSMENT.md","checks/alpha-sample-contribution.json"])]:
        record_event(APP,{**common,"event_id":"R029-"+eid,"stage":stage,"execution":execution,"verdict":verdict,"operation":operation,"reason":"Weapon source support does not establish contact/cross-layer style/final art; alpha RGB interpreted via actual composition",
            "inputs":["evidence/experiments/R029/contracts/trial-v1.json"],"outputs":["evidence/experiments/R029/"+n for n in names],"checks":[{"name":"new_final_frames","verdict":"NOT_RUN","value":0}]})
    print(json.dumps({"calls":2,"source_proxy_supported":1,"source_unknown":1,"new_final_frames":0,"journal":"L040_PENDING"}))


if __name__=="__main__":main()
