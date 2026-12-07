"""Record measured improvement, unresolved source gate and next bounded question."""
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
    report = read(BASE / "checks/geometry-report.json")
    assert [report["groups"][g]["scale_verdict"] for g in "AB"] == ["FAIL_SOURCE_SCALE", "UNKNOWN_SOURCE_SCALE"]
    assert not any(v["technical_support_excluding_trial_permission"] for v in report["groups"].values())
    history = BASE / "history/before-results"; history.mkdir(parents=True)
    for src in [BASE / "WORKFLOW.md", APP / "00_START_HERE.md", APP / "EXPERIMENT_PLAN.md"]:
        with (history / src.name).open("xb") as stream: stream.write(src.read_bytes())
    limits = ["One fixed SE/F03 case, one new image per group, same persistent role, not independent/blinded",
        "Crop occupancy, resampling, partial gray context and required coordinate wording are a framing package",
        "Upperarm is a projected sleeve-root/elbow proxy, not biological bone length; cloth makes elbow localization uncertain",
        "AI radial estimates are not statistical confidence intervals; nominal proximity alone is not PASS",
        "Right-hand/grasp/continuity support is visible2D only; grasp-axis remains unobservable in both",
        "Alpha review covers stated views only; no raw cleanup or all-edge certificate",
        "No source assembly, character, new animation or owner acceptance; old feet and shoulder defects remain"]
    outcome = {"id": "R030-OUTCOME-v1", "method_used": "0.23", "method_after": "0.23", "status": "SOURCE_PAIR_COMPLETE_NONE_ADOPTED",
        "fixed_case_count": 1, "image_calls": 2, "raw_images": 2, "retries": 0, "delivered_raw_calls": 2,
        "requested_canvas": [1024, 1024], "actual_native_canvas": [1254, 1254], "requested_canvas_conformant_sources": 0,
        "source_groups": 2, "complete_generated_component_sources": 2, "generated_layer_source_images": 2, "production_ready_layers": 0,
        "source_scale_fail": 1, "source_scale_unknown": 1, "source_proxy_supported": 0,
        "applicable_length_fields": {"denominator": 2, "PASS": 0, "FAIL": 1, "UNKNOWN": 1},
        "inapplicable_length_fields": 6, "required_location_fields": {"denominator": 4, "PASS": 2, "FAIL": 2, "UNKNOWN": 0},
        "handedness_ai_reviewed": 2, "RIGHT_SUPPORTED": 2, "handedness_unknown": 0, "unobservable_grasp_axis_sources": 2,
        "program_alert_images": {"denominator": 2, "FAIL": 1, "UNKNOWN": 1}, "ai_review_images": {"denominator": 2, "FAIL": 1, "UNKNOWN": 1},
        "same_image_alerts_not_independent_failures": True, "user_reviewed_sources": 0, "user_accepted_sources": 0,
        "generated_masks": 0, "diagnostic_composites": 0, "new_final_character_frames": 0, "new_animations": 0, "owner_accepted": 0,
        "groups": {g: {"scale": r["scale_verdict"], "ai_verdict": r["source_verdict_from_review"], "upperarm": r["lengths"]["shoulder_to_elbow_proxy"], "locations": r["supplementary"]["required_locations"], "hand": r["handedness_status"], "technical_source_support": r["technical_support_excluding_trial_permission"]} for g, r in report["groups"].items()},
        "improvement": "B root/elbow positions supported and nominal/interval upperarm much closer than A; source length interval still overlaps threshold",
        "adopted_default": False, "next_priority": "Prospectively fixed192 repeated ARM_HAND candidates with a small fixed call budget; no ROI/prompt/gate tuning after returned images. R031 not run/allowed here.",
        "limits": limits, "model_info": {"actual_configured_role_model": "gpt-6-luna", "backing_image_model": None}, "hold_active": True, "remaining_call_budget": 0}
    save(BASE / "outcome.json", outcome)
    text = (BASE / "WORKFLOW.md").read_text("utf-8").replace("狀態：呼叫前準備，尚無成果。", "狀態：兩次實際產圖完成；A 失敗、B 未知，均未採用。")
    text = text.replace("本輪目前的改善與不足仍為待測。", "本輪已完成下列量測與來源覆核。")
    text += """

## 實測結果與演化

兩張均由同一 Luna 會話各呼叫一次，無重試，實際回傳 1254×1254 RGBA，要求為 1024×1024。未重設尺寸或 alpha；實際底層影像模型仍 UNKNOWN。A 唯一呼叫與 output_hint 完整路徑、原圖 SHA 核對成功後才送 B，root 之後才檢視 A。兩個受限額度已關閉，全域 hold 持續 active。

| 本輪來源 | 袖根至肘投影估值 | 含估點半徑區間 | 原判準結果 |
| --- | ---: | --- | --- |
| A 全畫布 | 191.54 | 170.30–212.77 | FAIL |
| B 固定 192 | 54.06 | 48.55–59.58 | UNKNOWN_THRESHOLD_OVERLAP |

以上都是原 1024 場景的投影像素。導引 49.55，原允許區間 42.12–56.99。B 的袖根位置誤差 7.48±2.14、肘 4.09±3.37，均通過原 12 像素門檻。它明顯比 A 接近，但肘被布料覆蓋，兩端估點半徑合計後跨過長度上限；不能只取 54.06 這個中心值宣告通過。

兩張的可見右手閉握、前臂到腕掌連續性、2D 線稿與色塊有 AI 判讀支持。兩張拳內握軸都無法獨立定位，保留 null；三個武器相關長度各來源均不適用，沒有用掌心代填。沒有來源得到全部必要技術支持，也沒有試組許可、正式合成或使用者美術接受。

透明原圖的直接顯示曾呈現灰彩雜塊；正常 alpha 合成三底未見同樣現象，所看輪廓及原生局部未見連續暈帶。保留原始 RGBA，統計 alpha=1 的像素不代表可見污染；檢視範圍不推論整圖所有邊緣或其他動作。

哪一步改善：固定近景加座標換回共同畫布，這一對的位置與名目比例較近。哪一步仍不足：衣袖下的肘位置有觀測區間、長度仍未知；一次回圖也不能驗生成穩定性。下一輪先用小量固定條件重複候選驗變異，不再追著這張回圖縮窗、縮手或縮半徑。R031 尚未執行，須另立預算及精確預審。METHOD 維持 0.23，未將近景升為通用預設。

驗證：既有標準 unittest 共 90 項通過；兩張原圖、兩份原生觀測的量測與預覽在隔離目錄重播，9 個輸出逐位元相同。這只驗資料處理可重現，並非再次生成相同 AI 圖或獨立解剖覆核。網頁與最終凍結收據另附 checks。
"""
    (BASE / "WORKFLOW.md").write_bytes(text.encode())
    (BASE / "STATISTICS.md").write_text("""# R030 統計與分母

固定案例 1（atk01／SE／F03），A／B 各 1 次產圖，總 2 次，零重試。兩次皆交付原生 RGBA，但要求 1024、實際 1254，尺寸相符為 0／2，原圖不重設。

| 分類 | 分母與結果 |
| --- | --- |
| 完整臂手來源 | 2 張，全部保留；可生產來源 0 |
| 唯一適用長度 | 2 欄：FAIL 1、UNKNOWN 1、PASS 0 |
| 不適用長度 | 6 欄：肘至武器握點、柄、刃，各張三欄 |
| 必要位置 | 4 欄：A 兩項 FAIL，B 兩項代理 PASS |
| 程式指出需處理的來源 | 2／2：尺度 FAIL 1、UNKNOWN 1 |
| AI 覆核 | 2 張：同一批來源 FAIL 1、UNKNOWN 1，不與程式另加成四次失敗 |
| 可見手別／握姿／連續性 | 2 張均 AI 支持；使用者檢視 0、接受 0 |
| 無法觀測拳內握軸 | 2／2，記 null；不是錯手，也沒有冒充接觸通過 |
| 圖層與成果 | 2 張完整部件來源、0 可生產層、0 mask、0 試組、0 新人物格、0 新動畫 |

B 上臂估值 54.06／導引 49.55，但估點區間 48.55–59.58 跨原允許上限 56.99；來源整體仍 UNKNOWN。右手與位置支持不是來源全通過。AI 半徑為估計，不是統計信賴區間；同一持續會話單例不可推普遍成功率。

舊 R016-V002 的 64 格／56 份獨立內容與原時間軸保留；不是本輪新方法動畫驗證。原左右靴與肩臂接合回饋未結案。
""", encoding="utf-8")
    (BASE / "ASSESSMENT.md").write_text("""# R030 改善與不足

固定近景 B 的袖根、肘位置兩項在原容差內；袖根至肘的中心估值及含誤差區間也遠比新 A 接近導引。這是此固定案例的實測改善，並未取得來源全通過。

B 長度仍 UNKNOWN。衣袖下的肘無真實關節中心可見，不能為了讓估值落入門檻而降低半徑、改用護臂邊緣，或把袖根當生物肩關節。兩張右手閉握與腕掌連續性有可見圖形支持；兩張拳內握軸均已檢視，無法獨立定位。實際手劍接觸與肩部接合尚未試組。

本輪保留全件臂手，沒有新增腕縫，沒有按回圖外框縮回目標，也沒有更動完整劍。透明邊只對正常三底及所看局部作有限判讀。原生 alpha 與所有失敗、未知來源保留。

觀測語意與權限保護有改善：來源專用 wrapper 拒絕誤填的試組／正式合成許可，並將前臂腕掌連續性獨立列出。正式方法仍為 0.23；近景政策未升為預設。

下一步優先固定 192 條件作小量重複，驗同一生產方式的候選變異。若仍接近但未知，再另外設計袖根／肘可觀測性的導引對照；不能改寫這一輪判準。實際手劍 mask、肩甲、其他方向／相位與新八方向動畫都未完成。
""", encoding="utf-8")
    (BASE / "REPRODUCE.md").write_text("""# R030 重現範圍

1. 原封不動保留 attempts 的兩份 prompt、tool-packet、function-call、raw、gui-result、selected-execution-evidence。模型底層 UNKNOWN，不能承諾重新呼叫產生相同圖；本輪兩次額度已關閉。
2. 在根目錄執行 `python sprite-layer-lab/evidence/experiments/R030/verify_replay.py`。它在被忽略的 runtime 另建全新 APP 結構，拷入同一批 raw、觀測及依賴，執行既有量測、預覽與點圖，核對 9 份輸出 SHA。沒有新產圖，也不覆寫真實 catalog。
3. 實際共享頁驗證用 `node sprite-layer-lab/evidence/experiments/R030/verify_viewer.mjs`，依既有 HTTP 8765／QA Chrome 9228。它核對原生 hash、兩來源各九種檢視、禁止來源播放／假合成、舊 84 版資料、64 格 hash／原 745ms 與流程圖。
4. 保留查核 `verify_preservation.py` 使用基準提交 99dbfbc，比對原 40 篇 280 份發文 TXT／PNG及根目錄一份 TXT，並核對 R017–R029 凍結清單。

量測只換回原座標，不對回圖進行配準。透明底、閱讀裁窗與疊點屬診斷圖，沒有當人物像素輸出。相同本機 Python／Pillow／numpy／字型是逐位元重播依賴。
""", encoding="utf-8")
    entry = APP / "00_START_HERE.md"; text = entry.read_text("utf-8")
    text = text.replace("文件ID：DOC-ENTRY｜版本0.23", "文件ID：DOC-ENTRY｜版本0.24", 1).replace("狀態R029一張武器來源代理支持／R016基線保留／正式接受0", "狀態R030臂手A失敗B未知／R029武器候選保留／正式接受0", 1)
    lines = text.splitlines(keepends=True)
    lines.insert(4, "2026-11-28 R030 新臂手來源 A／B 各 1call：A 上臂投影191.54 FAIL；固定192近景 B 為54.06，區間48.55–59.58跨原上限56.99，仍 UNKNOWN。B 袖根／肘位置通過，兩張右手閉握及腕掌連續性有 AI 支持；握軸不可觀測，0採用／新人物／動畫。METHOD仍0.23，下一輪先驗固定條件變異。[來源與標點](http://127.0.0.1:8765/viewer/?v=R030#version=R030-B&direction=SE&frame=0&inspection=R030-points) · [逐步流程](evidence/experiments/R030/WORKFLOW.md) · [統計](evidence/experiments/R030/STATISTICS.md)。\n\n")
    entry.write_bytes("".join(lines).encode())
    plan = APP / "EXPERIMENT_PLAN.md"; text = plan.read_text("utf-8").replace("版本：0.18", "版本：0.19", 1)
    text += "\n## R030 實測與 R031 優先問題（2026-11-28）\n\nR030 連續臂手全畫布對固定192近景共2call，A尺度FAIL、B尺度UNKNOWN；B兩位置代理支持，但沒有可採用臂手。右手／握姿／連續性支持不代替全部來源與接合檢查。方法0.23保留，見[本輪流程](evidence/experiments/R030/WORKFLOW.md)。\n\nR031尚未執行：先固定R030-B的192視窗與同提示詞/原門檻，小量新候選看變異，事前定固定預算與是否全數完成。不能依回圖改窗、縮半徑或選近端點；只保留必要項目有支持的來源進後續獨立手劍接觸診斷。不得把單案例候選選擇率當八方向普遍正確率；每次仍須新預審與有界額度。\n"
    plan.write_bytes(text.encode())
    event = {"event_id": "EV-064", "recorded_at_utc": datetime.now(timezone.utc).isoformat(), "type": "R030_ARM_VIEWPORT_POSITION_IMPROVED_LENGTH_UNKNOWN", "method_used": "0.23", "method_after": "0.23", "image_calls": 2, "raw_images": 2, "source_scale_fail": 1, "source_scale_unknown": 1, "source_proxy_supported": 0, "new_final_frames": 0, "owner_acceptance": "NOT_REVIEWED", "record": "evidence/experiments/R030/outcome.json"}
    evolution = APP / "evolution.jsonl"; assert not any(json.loads(l)["event_id"] == event["event_id"] for l in evolution.read_text("utf-8").splitlines() if l.strip())
    with evolution.open("a", encoding="utf-8") as stream: stream.write(json.dumps(event, ensure_ascii=False) + "\n")
    sys.path.insert(0, str(APP / "tools"))
    from record_workflow_step import record_event
    record_event(APP, {"event_id": "R030-S05-SOURCE-REVIEW", "round_id": "R030", "actor": "root+existing Astra", "action": "atk01", "direction": "SE", "frame": "F03", "stage": "frame_review", "execution": "DONE", "verdict": "REVIEW",
        "operation": "兩來源原判準量測；A失敗、B未知，均不採用", "reason": "B位置與名目比例改善，但估點區間仍跨長度門檻；觀測與手別分開，無手劍接觸證據",
        "inputs": ["evidence/experiments/R030/reviews/astra-A-observations.json", "evidence/experiments/R030/reviews/astra-B-observations.json"], "outputs": ["evidence/experiments/R030/checks/geometry-report.json", "evidence/experiments/R030/outcome.json", "evidence/experiments/R030/STATISTICS.md"],
        "checks": [{"name": "adopted_sources", "verdict": "REVIEW", "value": 0}, {"name": "new_final_frames", "verdict": "NOT_RUN", "value": 0}]})
    print("R030 results documented; METHOD0.23 unchanged; no source adopted")


if __name__ == "__main__":
    main()
