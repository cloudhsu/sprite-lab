"""Describe both scheduled repeats and the historical sample without pooling cases."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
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
    report = read(BASE / "checks/geometry-report.json")
    contract = read(BASE / "contracts/trial-v1.json")
    assert len(report["groups"]) == 2
    for group in "AB":
        job = BASE / "attempts" / f"R031-SE-F03-ARM_HAND-{group}-A01"
        call = read(job / "selected-execution-evidence.json")
        exact = read(BASE / "checks" / (group + "-full-artifact-path.json"))
        assert call["actual_image_calls"] == 1 and call["raw_sha256"] == sha(job / "raw.png")
        assert exact["status"] == "EXACT_OUTPUT_HINT_FULL_PATH_VERIFIED" and exact["raw_sha256"] == call["raw_sha256"]
    assert read(BASE / "contracts/hold-close-receipt.json")["remaining_image_call_budget"] == 0
    rows = report["groups"]
    scales = Counter(r["scale_verdict"] for r in rows.values())
    lengths = Counter(r["lengths"]["shoulder_to_elbow_proxy"]["verdict"] for r in rows.values())
    locations = Counter(v["verdict"] for r in rows.values() for v in r["supplementary"]["required_locations"].values())
    hands = Counter(r["handedness_status"] for r in rows.values())
    supported = [g for g, r in rows.items() if r["technical_support_excluding_trial_permission"]]
    geometry_alerts = [g for g, r in rows.items() if r["scale_verdict"] != "PASS_PROXY_LENGTHS_ONLY" or any(v["verdict"] != "PASS_PROXY_INTERVAL_ONLY" for v in r["supplementary"]["required_locations"].values())]
    historical = read(BASE.parent / "R030/checks/geometry-report.json")["groups"]["B"]
    hist = {"round": "R030", "group": "B", "raw_sha256": historical["raw_sha256"], "scale": historical["scale_verdict"], "upperarm": historical["lengths"]["shoulder_to_elbow_proxy"],
        "technical_support": historical["technical_support_excluding_trial_permission"], "kept_original_unknown": True}
    limits = ["New2 literal-identical packets, historical1 separately; only one SE/F03 case, not independent or blinded",
        "Backing model identity and seed unexposed; describe observed call differences without seed-only attribution",
        "Upperarm sleeve/elbow projected proxies and AI radius estimates, not biological bone or statistical confidence",
        "Visible right-hand/grasp/continuity support separate; no weapon-derived grip in ARM_HAND, actual contact untested",
        "No source-only trial permission for masks/assembly/final characters; owner art acceptance unreviewed",
        "Prior shoulders/boot identity and new8direction animation remain unresolved; old64frame preservation not new validation"]
    outcome = {"id": "R031-OUTCOME-v1", "method_used": "0.23", "method_after": "0.23", "status": "FIXED_REPEATS_COMPLETE_SOURCE_ONLY",
        "fixed_case_count": 1, "new_image_calls": 2, "image_calls": 2, "raw_images": 2, "retries": 0, "scheduled_jobs_completed": 2,
        "authored_policy_groups": 1, "source_candidates": 2, "complete_generated_component_sources": 2, "complete_candidate_character_frames": 0, "generated_layer_source_images": 2, "production_ready_layers": 0,
        "source_scale_states": dict(scales), "applicable_length_fields": {"denominator": 2, "states": dict(lengths)}, "inapplicable_length_fields": 6,
        "required_location_fields": {"denominator": 4, "states": dict(locations)}, "handedness_ai_reviewed": 2, "handedness_states": dict(hands),
        "source_proxy_supported": len(supported), "followup_source_candidates": supported, "source_quality_support_is_not_adoption": True,
        "program_geometry_alert_sources": {"denominator": 2, "source_keys": geometry_alerts, "count": len(geometry_alerts), "uses_stored_AI_points": True},
        "ai_review_images": {"denominator": 2, "verdicts": {g: r["source_verdict_from_review"] for g, r in rows.items()}},
        "program_and_AI_same_images_not_independent_failures": True, "user_reviewed_sources": 0, "user_accepted_sources": 0,
        "generated_masks": 0, "diagnostic_composites": 0, "adopted_sources": 0, "new_final_character_frames": 0, "new_animations": 0, "owner_accepted": 0,
        "historical_fixed192_source": hist, "historical_plus_new_description": {"source_images": 3, "fixed_cases": 1, "new_source_images": 2, "historical_source_images": 1, "technical_support_count": len(supported) + int(hist["technical_support"]), "general_success_rate_claimed": False},
        "groups": {g: {"scale": r["scale_verdict"], "upperarm": r["lengths"]["shoulder_to_elbow_proxy"], "locations": r["supplementary"]["required_locations"], "hand": r["handedness_status"], "technical_source_support": r["technical_support_excluding_trial_permission"], "raw_sha256": r["raw_sha256"]} for g, r in rows.items()},
        "model_info": {"actual_configured_role_model": "gpt-6-luna", "backing_image_model": None, "seed": None}, "adopted_default": False,
        "next_priority": "If necessary source support exists, preflight a separate actual2D hand/weapon contact diagnostic using complete fixed-map sources; otherwise revisit component grouping/observability in another controlled trial, keeping these results.", "limits": limits}
    save(BASE / "outcome.json", outcome)
    history = BASE / "history/before-results"; history.mkdir(parents=True)
    with (history / "WORKFLOW.md").open("xb") as stream: stream.write((BASE / "WORKFLOW.md").read_bytes())
    text = (BASE / "WORKFLOW.md").read_text("utf-8").replace("狀態：呼叫前準備，尚無新圖。", "狀態：固定兩次呼叫完成，保留各候選判讀；來源專用，尚無人物或試組。")
    text += "\n\n## 本輪實際結果\n\n兩次預定呼叫均完成、零重試；逐一核對實際唯一呼叫、完整原始 output_hint 路徑及 raw SHA。兩次額度已關閉，hold 仍 active。原圖保留原生畫布與 alpha，實際底層產圖模型及 seed 仍 UNKNOWN。\n\n"
    text += "| 新候選 | 袖根至肘估值 | 含估點半徑區間 | 尺度／來源支持 |\n| --- | ---: | --- | --- |\n"
    for g, r in rows.items():
        length = r["lengths"]["shoulder_to_elbow_proxy"]; interval = length["estimated_interval"]
        value = "UNKNOWN" if length["value"] is None else f"{length['value']:.2f}"
        bounds = "UNKNOWN" if interval is None else f"{interval[0]:.2f}–{interval[1]:.2f}"
        text += f"| {g} | {value} | {bounds} | {r['scale_verdict']}／必要來源支持 {r['technical_support_excluding_trial_permission']} |\n"
    text += f"\n所有數字回同一1024場景，導引49.55，原容許42.12–56.99、位置12像素。新來源必要技術支持 {len(supported)}／2，本輪未選入試組，兩份原圖保留供後續比較，不計採用或使用者接受。歷史R030-B仍54.06、48.55–59.58、UNKNOWN；合列是同一姿勢3張來源的描述，不能當3個獨立案例或普遍成功率。\n"
    text += "\n名目值、估點區間、位置、右手、握姿、腕掌連續性均分欄。拳內握軸看不出保留null，實際手劍接觸、前後指掌mask與人物肩部接合沒有在本輪試作。改善與不足以這兩張回圖為限，不把同封包差異專歸隨機種子。量測、檢視器與重播的收據另附 checks，AI覆核不代替使用者美術接受。\n"
    (BASE / "WORKFLOW.md").write_bytes(text.encode())
    stats = "# R031 統計與分母\n\n新資料只有同一SE/F03固定案例的兩次預定執行，兩份模型封包逐位元相同。總2call／2raw／零retry，完整臂手來源2，完整人物候選格0，正式層0、mask0、試組0、新人物0、新動畫0。\n\n"
    stats += "```json\n" + json.dumps({"new_scale_states": dict(scales), "new_applicable_lengths": dict(lengths), "new_required_positions": dict(locations), "new_hand_states": dict(hands), "new_necessary_source_support": len(supported), "program_geometry_alerts": geometry_alerts, "user_reviewed": 0, "user_accepted": 0, "historical_plus_new": outcome["historical_plus_new_description"]}, ensure_ascii=False, indent=2) + "\n```\n\n"
    stats += "程式幾何檢查使用同一批AI標點，AI覆核也看同兩張來源，不把兩者相加成雙倍失敗。各來源三個武器相關長度不適用，共六欄；掌中心不可代握軸。右手與連續性圖像支持不是骨長、接觸、正式合成或使用者接受。歷史R030-B保留原未知，不因新候選而改判。\n"
    (BASE / "STATISTICS.md").write_bytes(stats.encode())
    evolution = APP / "evolution.jsonl"; event = {"event_id": "EV-066", "recorded_at_utc": datetime.now(timezone.utc).isoformat(), "type": "R031_LITERAL_IDENTICAL_ARM_SOURCE_REPEATS", "method_used": "0.23", "method_after": "0.23", "image_calls": 2, "raw_images": 2, "source_proxy_supported": len(supported), "complete_candidate_character_frames": 0, "new_final_frames": 0, "owner_acceptance": "NOT_REVIEWED", "record": "evidence/experiments/R031/outcome.json"}
    assert not any(json.loads(l)["event_id"] == event["event_id"] for l in evolution.read_text("utf-8").splitlines() if l.strip())
    with evolution.open("a", encoding="utf-8") as stream: stream.write(json.dumps(event, ensure_ascii=False) + "\n")
    sys.path.insert(0, str(APP / "tools")); from record_workflow_step import record_event
    record_event(APP, {"event_id": "R031-S05-SOURCE-REVIEW", "round_id": "R031", "actor": "root+existing Astra", "action": "atk01", "direction": "SE", "frame": "F03", "stage": "frame_review", "execution": "DONE", "verdict": "REVIEW",
        "operation": "同封包兩個新來源與歷史候選分開判讀及計數", "reason": "保留所有回圖，幾何／手別／連續性分開；必要支持只進後續候選、不授權試組",
        "inputs": ["evidence/experiments/R031/reviews/astra-A-observations.json", "evidence/experiments/R031/reviews/astra-B-observations.json"], "outputs": ["evidence/experiments/R031/outcome.json", "evidence/experiments/R031/STATISTICS.md"], "checks": [{"name": "followup_source_candidates", "verdict": "REVIEW", "value": len(supported)}, {"name": "new_final_frames", "verdict": "NOT_RUN", "value": 0}]})
    print(json.dumps({"status": "FIXED_REPEATS_DOCUMENTED", "new_source_support": len(supported), "new_sources": 2, "historical_sources_separate": 1, "new_final_frames": 0}))


if __name__ == "__main__":
    main()
