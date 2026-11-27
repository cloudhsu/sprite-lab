"""Record actual A/V outcomes, including unobservable attachment and hand status."""
from pathlib import Path
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text(encoding="utf-8"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    geometry=read(BASE/"checks/geometry-report.json")
    observations={g:read(BASE/"reviews"/f"astra-{g}-observations.json") for g in "AV"}
    assert all(row["source_verdict"]=="FAIL_SOURCE_SCALE" for row in geometry["groups"].values())
    assert all(o["handedness"]["status"]=="UNKNOWN" and not o["production_composite_allowed"] for o in observations.values())
    assert geometry["groups"]["V"]["points"]["sleeve_root"]["xy"] is None
    assert geometry["groups"]["V"]["diagnostic_translation_only"] is None
    ratios={}
    for g,row in geometry["groups"].items():
        blade,hilt=row["lengths"]["guard_tip"],row["lengths"]["pommel_guard"]
        ratios[g]={"blade_to_hilt":blade["value"]/hilt["value"],"guide":blade["expected"]/hilt["expected"],
            "estimated_ratio_interval":[blade["estimated_interval"][0]/hilt["estimated_interval"][1],blade["estimated_interval"][1]/hilt["estimated_interval"][0]]}
    save(BASE/"checks/weapon-ratio-diagnostic.json",{"id":"R025-WEAPON-RATIO-DIAGNOSTIC","groups":ratios,
        "limits":"Shared endpoints, not independent evidence or replacement acceptance gate; no3D inference","geometry_report_sha256":sha(BASE/"checks/geometry-report.json")})
    outcome={"id":"R025-OUTCOME","status":"COMPLETED_REJECTED_SOURCE_PAIR","method_used":"0.20","action":"atk01","direction":"SE","frame":"F03",
        "intervention":"Guide-only predeclared704 viewport of target/body enlarged to1024, canonical pixel-center inverse; fixed original material/grip",
        "image_calls":2,"raw_images":2,"automatic_retries":0,"transport_failures_before_model":0,
        "groups":{g:{"calls":1,"source_verdict":row["source_verdict"],"handedness":observations[g]["handedness"]["status"]} for g,row in geometry["groups"].items()},
        "component_source_candidates":2,"visible_component_extents":2,"independently_locatable_sleeve_root":1,
        "AI_RIGHT_supported":0,"AI_hand_unknown":2,"confirmed_wrong_hand":0,"source_geometry_pass":0,"source_geometry_fail":2,
        "known_length_failures":sum(m["verdict"]=="FAIL" for row in geometry["groups"].values() for m in row["lengths"].values()),
        "unknown_required_lengths":1,"program_geometry_problem_images":2,"AI_visual_problem_images":2,
        "extra_BODY_or_other_parts_visible":0,"new_formal_output_masks":0,"new_final_character_frames":0,"new_animations":0,
        "owner_reviewed":0,"owner_accepted":0,"owner_acceptance":"NOT_REVIEWED","selection":"REJECT_A_AND_V_KEEP_EXISTING_BASELINE",
        "lengths_canonical1024":{g:{k:v["value"] for k,v in row["lengths"].items()} for g,row in geometry["groups"].items()},
        "pair_result":"V three comparable lengths farther from guide than newA; upper-arm proxy/shoulder translation unknown. One sample each, no general causal effect.",
        "measurement_improvement":"Retain bound v1, use independently reviewed v2; actual null sleeve attachment leaves upper-arm and root translation unknown, other lengths retained; axis status attributed to image review",
        "model_info":{"configured_role_model":"gpt-6-luna","provider_returned_model":None,"backing_image_model":None},
        "journal_assessment":"New topic: fixed inverse comparison and unknown observation handling; one L038 draft planned, not per-image posts",
        "next_priority":"Prompt-only generate-vs-in-place repaint first-reference instruction, same full-canvas four inputs; separate contract/review, NOT_RUN",
        "limits":["n1per group, persistent role, not blinded/independent","Input viewport changes occupancy/effective sampling together",
            "Image proxies and estimated radial uncertainty, not bone truth","Both hand identities UNKNOWN, V attachment unknown",
            "No new final art, animation or eight-direction improvement; existing baseline retained"]}
    save(BASE/"outcome.json",outcome)
    with (BASE/"STATISTICS.md").open("x",encoding="utf-8") as stream:stream.write("""# R025 分母與去留

| 項目 | 數量 | 範圍／判準 |
| --- | ---: | --- |
| 實際imagegen／raw | 2／2 | 新A1、V1，要求1024²回1254²；exact artifact配對 |
| 重試／模型前派送失敗 | 0／0 | 既有GUI Luna，不替換角色 |
| 完整可見首尾來源／袖根可獨立定位 | 2／1 | V有袖末輪廓，附著中心仍UNKNOWN，不補造點 |
| AI RIGHT支持／手別UNKNOWN／已確認錯手 | 0／2／0 | 可讀握持不代表足以區分掌背 |
| 來源尺度PASS／FAIL | 0／2 | A三段FAIL刃長代理PASS；V三段FAIL上臂UNKNOWN |
| 程式幾何問題圖／AI視覺問題圖 | 2／2 | 使用同份AI點位，不相加成4圖或獨立證據 |
| 已知長度FAIL／必要長度UNKNOWN | 6／1 | 多段共享端點，不增加主要圖片分母 |
| BODY或額外部件混入 | 0／2 | 目視原圖及三底；alpha>=1淡點不等於額外部件 |
| 新正式mask／人物／動畫 | 0／0／0 | 來源必要門檻未過而未執行，不計合成失敗 |
| 使用者檢視／接受 | 0／0 | NOT_REVIEWED，不以AI替代 |

量測先在1254原生圖標點，依A全畫布、V固定ROI的像素中心逆映射還原同1024座標；半徑同倍率傳播，不以回圖bbox或錨點fit。V上臂代理、袖根位置與平移均UNKNOWN；軸中心偏差約4.7，端點誤差不支持確認3px失敗。底層影像模型UNKNOWN。
""")
    with (BASE/"ASSESSMENT.md").open("x",encoding="utf-8") as stream:stream.write("""# R025 改善與不足

固定視窗未產生可用來源，本輪停止，不再調ROI大小。V的肘到衍生握點159.95、柄長83.99、刃長269.53，均超導引66.17／39.90／186.21；本對三項比新A更偏離。未知上臂不填零或推估袖根，未知手別不算正確，也不直接算已確認錯手。

已驗證的是輸入完整性與固定座標比較：ROI僅由舊導引定義，V兩張可逐點重建，圖2/3未改；新回圖未參與選窗。這仍同時改變畫布占比及有效取樣，只有各一次，不知底層是否另裁切，不推普遍效果。

本輪也實際暴露檢查程式的限制。Astra在產圖前指出v1契約繼承舊全畫布公式，0call前追加v2修正，prompt／像素未改；另指出量測v1假設所有點可見且硬填近似共線。bound v1原樣保留，另存v2、以三項標準測試及既有Astra核可後執行。V真實null袖根使必要長度與平移UNKNOWN，其餘可觀測量仍計算；軸定性依實圖為REVIEW_SLIGHT_AXIS_OFFSET，不當確定3px失敗。

下一輪依Astra建議，只改第一張圖的任務語句：由依圖生成比較原位材質重繪，強調沿原袖根／肘彎／柄尾／護手／尖端位置保留投影長度。全畫布四參考、分組、相位、判準與新控制不變。此為待凍結試驗，未放行新call，不保證像素鎖定或左右手。
""")
    with (BASE/"REPRODUCE.md").open("x",encoding="utf-8") as stream:stream.write("""# R025 儲存來源重播

複製analyze_pair.py、measure_geometry_v2.py、viewport.py、contracts/trial-v2.json、inputs/01-A-target1024.png、兩組原圖與astra-A/V-observations.json到全新runtime/REPLAY-R025-*；建立checks/previews後依序執行兩腳本。比較raw-pixel-report、geometry-report、guide-A-V-canonical及A/V三底五份輸出hash。全新隔離目錄，不寫原實驗。

bound measure_geometry.py是未執行的v1，為保留preflight證據而不改；實際分析用經Astra覆核的measure_geometry_v2.py。重播只驗算保存來源與相同本機Python/Pillow/numpy/字型，不呼叫模型、不宣稱隨機產圖能逐位元重現；AI估點重算不是新獨立觀察。
""")
    path=BASE/"WORKFLOW.md";before=path.read_bytes()
    with (BASE/"history/WORKFLOW-v3-source-pending.md").open("xb") as stream:stream.write(before)
    text=before.decode().replace("版本3｜","版本4｜",1).replace("狀態RAW_PAIR_COMPLETE_REVIEW_PENDING","狀態COMPLETED_REJECTED_SOURCE_PAIR")
    text=text.replace("V交既有Astra原生估點，尚待判讀。","V原生觀測為袖根null／手別UNKNOWN，三段可比較長度全FAIL；上臂代理與肩點平移保持未知。")
    text=text.replace("8. 未執行：結果過必要來源門檻才談同座標正式合成；否則保留失敗與mask／座標／診斷，停止本輪。依新發現評估日誌，不預先新增一篇。","8. 已停止正式合成：2raw、2來源FAIL，0新正式mask／人物／動畫；A/V手別均UNKNOWN。本輪停止調ROI，下一輪僅比較主提示詞的依圖生成與原位重繪。依固定逆映射與未知值的新經驗，評估一篇L038草稿，不將來源失敗當普遍效果。")
    text=text.replace("仍不足：A來源失敗，V待source覆核，不宣稱來源比例已改善。","仍不足：兩來源都失敗，無新美術或八方向改善。")
    text+="\n\n| canonical1024投影距離 | 導引 | A | V |\n| --- | ---: | ---: | ---: |\n| 袖根到肘代理 | 49.55 | 81.89 | UNKNOWN |\n| 肘到衍生握點 | 66.17 | 110.56 | 159.95 |\n| 柄尾到護手 | 39.90 | 75.95 | 83.99 |\n| 護手到尖端 | 186.21 | 192.15 | 269.53 |\n\n[統計](STATISTICS.md) · [改善與不足](ASSESSMENT.md) · [重播範圍](REPRODUCE.md) · [實際觀測與逆映射量測](checks/geometry-report.json)。\n"
    path.write_bytes(text.encode())
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    common={"round_id":"R025","actor":"root+existing Astra","action":"atk01","direction":"SE","frame":"F03"}
    for event in [
        {"event_id":"R025-S07-PAIR-SOURCE-REVIEW","stage":"frame_review","execution":"DONE","verdict":"FAIL","operation":"Measure observable native points with predeclared inverse; retain V null attachment","reason":"Both sources fail, both hand identities unknown; no invented root translation","inputs":["evidence/experiments/R025/reviews/astra-V-observations.json","evidence/experiments/R025/reviews/astra-measure-v2.json"],"outputs":["evidence/experiments/R025/checks/geometry-report.json","evidence/experiments/R025/outcome.json"],"checks":[{"name":"source_scale","verdict":"FAIL","value":"0/2"},{"name":"handedness","verdict":"UNKNOWN","value":"2/2"}]},
        {"event_id":"R025-S08-COMPOSE-STOPPED","stage":"compose","execution":"STOPPED","verdict":"NOT_APPLICABLE","operation":"Reject source pair and stop this viewport trial","reason":"Fixed viewport did not meet necessary geometry; unknown hands not promoted","inputs":["evidence/experiments/R025/outcome.json"],"outputs":["evidence/experiments/R025/WORKFLOW.md","evidence/experiments/R025/STATISTICS.md","evidence/experiments/R025/ASSESSMENT.md"],"checks":[{"name":"new_formal_composites","verdict":"NOT_RUN","value":0},{"name":"owner_acceptance","verdict":"NOT_RUN"}]}]:
        print(json.dumps({"event":event["event_id"],"status":record_event(APP,common|event)["status"]}))


if __name__=="__main__":main()
