"""Adopt reference-semantic safeguards without accepting or regrading old art."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
read = lambda p: json.loads(p.read_text("utf-8"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def main():
    report = read(BASE / "checks/calibration-report.json")
    assert report["unmarked_guide"]["lengths"]["shoulder_to_elbow_proxy"]["verdict"] == "UNKNOWN_UNOBSERVABLE"
    assert report["known_geometry"]["cap_visibility"]["visible_or_equal_depth_cap_samples512"] == 0
    assert report["rendered_marker_recovery_secondary"]["decoded_PNG_pixels_equal_in_memory_design"] is True
    before = (APP / "METHOD.md").read_bytes()
    assert before == (BASE / "inputs/METHOD-used.snapshot.md").read_bytes()
    history = BASE / "history/before-authority-update"; history.mkdir(parents=True)
    for name in ("METHOD.md", "00_START_HERE.md", "EXPERIMENT_PLAN.md"):
        with (history / name).open("xb") as stream: stream.write((APP / name).read_bytes())
    outcome = {"id": "R032-OUTCOME-v1", "method_used": "0.23", "method_after": "0.24", "status": "REFERENCE_CALIBRATION_ONLY_NO_ART_ADOPTION", "fixed_case_count": 1,
        "image_calls": 0, "raw_images_from_generation": 0, "complete_candidate_character_frames": 0, "production_ready_layers": 0, "new_final_character_frames": 0, "new_animations": 0, "owner_accepted": 0,
        "primary_unmarked_guide_observations": {"images": 1, "required_points": 2, "independently_localized": 0, "UNKNOWN_UNOBSERVABLE": 2},
        "optional_distinct_visible_points": 2, "known_coordinate_controls": {"exact_design": "PASS_PROXY_LENGTHS_ONLY", "saved_PNG_recovery_secondary": "PASS_PROXY_LENGTHS_ONLY", "independent_cases": 1},
        "known_center_length": report["exact_designed_marker_control"]["lengths"]["shoulder_to_elbow_proxy"]["value"],
        "different_visible_features_distance_not_graded": report["optional_visible_feature_pair"]["distance"],
        "shoulder_cap_samples512": report["known_geometry"]["cap_visibility"], "rendered_guide_pixel_equal": True,
        "half_pixel_convention": "Legacy targets are rounded boundary coordinates, about+.5 from center-index; common endpoint offset cancels from length, not a length-excess explanation",
        "hypothesis_result": "Unmarked old image definitions are not observable on this guide; interchangeability with rig centers unsupported. Does not establish magnitude of R031 annotation bias.",
        "source_proxy_supported": 0, "adopted_sources": 0, "production_masks": 0, "contact_diagnostics_performed": 0,
        "historical_verdicts_rewritten": 0, "historical_raw_or_points_changed": False, "hold_byte_identical": True,
        "method_changes": ["Explicit landmark kinds and observation provenance", "Require evidence of homologous endpoints before numerical comparison", "Version future boundary/center-index targets instead of shifting old data", "Allow separately contracted reject-only contact screens, with UNKNOWN retained and no adoption permission"],
        "next_priority": "R033 proposed zero-call reject-only contact screen of complete existing2D arm/hand and weapon at original fixed inverses. Only clear separation beyond uncertainty may reject; overlap or hidden contact remainsUNKNOWN. Not yet run or approved as an exact contract.",
        "limits": ["OneSE/F03 scaffold case; no finger anatomy, biological bone or8direction acceptance", "Reviewer saw previous pose/targets, not blind; new markers withheld until primary observations locked", "Known marker PASS only validates mapping/processing, not generated sprite correctness", "Visible rim/material transition64.91 is not comparable to center distance49.55", "No numerical art annotation bias, no retrospective source promotion, no new final characters", "Shoulder-cap visibility claim covers107sample positions in this case, not every continuous point"]}
    save(BASE / "outcome.json", outcome)
    addition = """

## 0.24 量點同位性、可觀測性與僅排除的診斷分支（R030～R032）

R030／R031固定近景三張臂手來源皆長度UNKNOWN，原圖、估點、半徑與判定保留。R032先以同一未改導引校準：既有Astra依舊圖像定義無法定位切面中心與衣褶肘彎，主點均null；精確3D中心及已存PNG標記取回則通過原換算。這一對結果只分清已知座標處理與圖像可觀測性，不證明舊人物正確或量出其標點偏差。肩端面107個投影採樣在本格均被較近臂表面遮住；不推廣為全部視角或連續表面證明。

每個新量點須明列種類與來源：RIG_JOINT_CENTER、VISIBLE_EDGE、MATERIAL_BOUNDARY、DESIGNED_MARKER或AI_IMAGE_PROXY，以及原生畫布、座標慣例、獨立觀測／衍生值、可見性、估點半徑與對應證據。名字相似不等於同位；先確認端點可比較，再談長度或殘差。不同特徵、沒有對應或不可觀測時標UNKNOWN／NOT_COMPARABLE，不能把下緣、色塊接縫、掌心或導引中心換填成缺失骨點。圖像衣料交界不當生物關節真值。

對照先保留未標記圖的實際觀測與hash，再揭示新計算標記。標記控制通過只支持計算或取回流程，不增加生成模型正確圖的分母。R032同張導引的中心距49.55與可見下緣至材質交界64.91是不同端點，未使用同一關節門檻比較。原門檻與歷史判定不因校準而放寬。

新契約要分開raster邊界座標與像素中心索引：本renderer在index+.5採樣，512至1024邊界座標乘2，中心索引為該邊界值減.5。局部視窗換算仍依已聲明像素中心公式。既有0.23目標接近邊界值，與中心索引約差半像素；兩端共通位移不造成線段變長。未來數值修正須在新版本目標中明列，不批次平移舊raw、標點、圖層或接受狀態。

0.22的必要來源門檻繼續管「有支持後試組」與正式mask／人物合成，未知仍不通過。另新增範圍更窄、用途不同的研究分支：可另立明確契約作零產圖、僅排除明顯不相容的可見接觸診斷。它不宣稱來源已合格，不回寫舊診斷／採用布林，也不輸出可採用人物。契約必須綁來源、完整部件、原逆映射、誤差與停止條件；不得為湊接觸縮放、拉伸或隱藏缺件。只有可見握區與柄段在納入定位誤差後仍明確分離，才判該註冊組合不相容；重疊、握軸不可見或前後遮擋不明均UNKNOWN，不設「重疊即通過」。這是明示的reject-only診斷分流，不能拿來繞過有支持試組或正式採用門檻；實作仍須另輪精確覆核。

本節採用量測語意與研究分流的改進，沒有提升已實測整格／八方向動畫正確率，也沒有使用者美術接受。後續實際手劍接觸、肩甲接合、左右靴與完整動作仍待實圖驗證。來源：[R031](evidence/experiments/R031/WORKFLOW.md)、[R032逐步流程](evidence/experiments/R032/WORKFLOW.md)、[校準報告](evidence/experiments/R032/checks/calibration-report.json)、[原生未標記觀測](evidence/experiments/R032/reviews/astra-unmarked-observations.json)。
"""
    old_header = "版本：0.23".encode(); assert before.count(old_header) == 1
    newline = "\r\n" if before.count(b"\r\n") == before.count(b"\n") else "\n"
    after = before.replace(old_header, "版本：0.24".encode(), 1) + addition.replace("\n", newline).encode()
    (APP / "METHOD.md").write_bytes(after)
    with (BASE / "inputs/METHOD-after-0.24.snapshot.md").open("xb") as stream: stream.write(after)
    save(BASE / "checks/method-evolution.json", {"method_used": "0.23", "method_after": "0.24", "used_snapshot_sha256": hashlib.sha256(before).hexdigest(), "after_snapshot_sha256": hashlib.sha256(after).hexdigest(),
        "after_snapshot_created_after_calibration": True, "old_raw_observations_thresholds_verdicts_unchanged": True, "not_claimed": "Improved generated art, accepted source, fullframe or8direction animation", "new_branch_execution": "NOT_RUN; requires separate exact contract"})
    (BASE / "ASSESSMENT.md").write_text("""# R032 結論與不足

這輪確認的是量點的可觀測限制。幾何柱端面中心等於rig中心；導引上的完整切面中心和衣褶肘彎卻看不出，兩個主點留null。這不構成可比較的未標記上臂長度，更不能據此計算R031美術圖偏差。已知標記算術與PNG取回通過，只支持這些處理步驟。

可見下緣、灰藍交界與rig中心是不同特徵。兩個可見點間64.91未套用49.55中心距的容差，沒有拿錯誤點對來宣告過長。肩端面本格107個投影樣本皆被遮；對其他點／視角不作外推。半像素慣例差別需要明列，但共通偏移在長度相減時抵銷，不能當臂長偏差的根因。

改善：量測前先核端點同位性，分開圖像觀測與設計標記，版本化座標慣例，建立只作排除的新診斷分支。仍不足：沒有生成新人物，也未證明舊來源比例正確、手已握住劍或肩甲能接合。舊三張近景來源全部UNKNOWN保留。

下一輪才可另立零呼叫、同原逆映射的接觸排除診斷。它不能繼承來源已合格的假設，不能因輪廓重疊就算握住；真正的來源支持、合成與使用者接受仍分開。
""", encoding="utf-8")
    (BASE / "REPRODUCE.md").write_text("""# R032 重現範圍

1. 契約、13份原始輸入拷貝、未標記觀測及其鎖定hash是校準輸入。METHOD-used是0.23；METHOD-after快照於校準後建立，不能冒充事前輸入。
2. `python sprite-layer-lab/evidence/experiments/R032/verify_replay.py` 在被忽略的新runtime目錄重跑同幾何／同AI觀測，五份報告與圖逐位元相同。沒有再叫Astra觀測或產圖。
3. `calibrate.py` 的主對照用精確設計點，次要對照先存PNG、讀回RGBA驗相同像素，再按顏色取中心；兩者不是獨立姿勢案例。初版使用記憶體取回，修版保留history，數值逐項確認相同。
4. `node sprite-layer-lab/evidence/experiments/R032/verify_viewer.mjs` 實際核原導引SHA、五種檢視、禁播／無假合成、流程SVG與R032進度；舊88個版本內容保留。

受同一本機Python/numpy/Pillow/字型影響；重播證明確定性處理可重現，不是美術或解剖真值。image_gen從未在本輪呼叫，generation-hold原位元保持不變。
""", encoding="utf-8")
    entry = APP / "00_START_HERE.md"; text = entry.read_text("utf-8").replace("文件ID：DOC-ENTRY｜版本0.25", "文件ID：DOC-ENTRY｜版本0.26", 1)
    text = text.replace("狀態R031固定臂手兩候選仍未知／R029武器候選保留／正式接受0", "狀態R032量點校準／舊臂手UNKNOWN保留／正式接受0", 1)
    lines = text.splitlines(keepends=True); lines.insert(4, "2026-11-28 R032零產圖校準：未標記導引兩個舊定義主點不可觀測；已知中心49.5486及PNG標記取回通過原換算。肩端面投影107採樣、可見0，僅限本格；可見下緣／交界64.91是另一對特徵，未套關節門檻。METHOD0.24加入量點同位性、座標慣例與獨立reject-only診斷分支；舊R030/R031 UNKNOWN不改，0新來源／人物／動畫。[導引校準](http://127.0.0.1:8765/viewer/?v=R032#version=R032-GUIDE&direction=SE&frame=0&inspection=R032-points) · [流程](evidence/experiments/R032/WORKFLOW.md) · [統計](evidence/experiments/R032/STATISTICS.md)。\n\n")
    entry.write_bytes("".join(lines).encode())
    plan = APP / "EXPERIMENT_PLAN.md"; text = plan.read_text("utf-8").replace("版本：0.20", "版本：0.21", 1)
    text = text.replace("目前方法來源：[METHOD.md](METHOD.md) 0.23", "目前方法來源：[METHOD.md](METHOD.md) 0.24", 1)
    text += "\n## R032校準完成與R033接觸排除提案（2026-11-28）\n\nR032影像呼叫0，未標記原主點null、已知中心控制通過、肩端面本格107樣本皆遮住。METHOD0.24分開量點種類／同位性與座標慣例，不回改R031判定。\n\nR033尚未執行／尚無精確契約：擬用完整R031臂手與R029-B武器，綁原逆映射和誤差作零呼叫reject-only接觸診斷。不移動fit、不縮劍、不做人物採用。僅能以含誤差仍明確分離拒絕該註冊組合；重疊、拳內握軸或前後遮擋不明維持UNKNOWN。這是新範圍診斷，不回寫舊試組許可；正式來源／合成門檻仍有效。\n"
    plan.write_bytes(text.encode())
    event = {"event_id": "EV-067", "recorded_at_utc": datetime.now(timezone.utc).isoformat(), "type": "R032_REFERENCE_SEMANTICS_AND_VISIBILITY_CALIBRATION", "method_used": "0.23", "method_after": "0.24", "image_calls": 0, "new_model_sources": 0, "new_final_frames": 0, "old_verdicts_changed": 0, "owner_acceptance": "NOT_REVIEWED", "record": "evidence/experiments/R032/outcome.json"}
    evolution = APP / "evolution.jsonl"; assert not any(json.loads(l)["event_id"] == event["event_id"] for l in evolution.read_text("utf-8").splitlines() if l.strip())
    with evolution.open("a", encoding="utf-8") as stream: stream.write(json.dumps(event, ensure_ascii=False) + "\n")
    print(json.dumps({"status": "RESULTS_AND_METHOD_DOCUMENTED", "method_used": "0.23", "method_after": "0.24", "new_image_calls": 0, "historical_verdicts_changed": 0}))


if __name__ == "__main__":
    main()
