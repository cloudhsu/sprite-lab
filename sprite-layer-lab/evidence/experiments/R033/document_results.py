"""Close the bounded diagnostic; never promote it to source or character acceptance."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
read = lambda p: json.loads(p.read_text("utf-8-sig"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def text(path, value):
    with path.open("x", encoding="utf-8") as stream:
        stream.write(value.strip()+"\n")


def main():
    report = read(BASE / "checks/contact-report.json")
    assert report["counts"]["unknown_pairs"] == 2 and report["counts"]["rejected_fixed_pairs"] == 0
    assert (APP / "METHOD.md").read_bytes() == (BASE / "inputs/METHOD-used.snapshot.md").read_bytes()
    assert (APP / "runtime/generation-hold.json").read_bytes() == (BASE / "inputs/hold-before.json").read_bytes()
    for row in read(BASE / "contracts/trial-v2.json")["fixed_inputs"]:
        assert sha(APP / row["copy"]) == row["sha256"] == sha(APP / row["source"])
    next_step = "SE/F03固定R029-B完整劍與原位握柄，先取得同視角且可辨拇指／屈指前後的握持參照，再測後掌→原柄→前指是否重現可見交界；參照不清就停在導引。另立契約，尚未執行。"
    save(BASE / "reviews/astra-final-review.json", {"archive_allowed": True,
        "source": "Actual existing /root/astra_art_review final response; root transcription",
        "actual_visual_review": "Two4xcommon-crop reading panels and all four complete1024 overlays",
        "arithmetic": "Both expanded pair boxes intersect in both axes; both gap lower bounds0; UNKNOWN_NOT_EXCLUDED",
        "A_arm_in_front": "屈指輪廓連續，拳峰遮住護手下緣小段；掌根下方露短柄與銀柄尾",
        "A_weapon_in_front": "深柄蓋過拳中央指節，拇指側露在柄旁",
        "B_arm_in_front": "四指與拇指交疊線條可讀，握柄中段被閉拳遮住，柄尾露腕側",
        "B_weapon_in_front": "柄身蓋數段屈指橫線，左右露手輪廓；仍無可見實際繞柄的手指",
        "limits": "Only proves pixel coverage differences; fist axis/depth unresolved, old upperarmUNKNOWN and assemblyfalse unchanged",
        "next_minimal_experiment": next_step, "owner_acceptance": "NOT_REVIEWED"})
    save(BASE / "outcome.json", {"id": "R033-OUTCOME", "status": "CONTACT_ENVELOPE_NOT_EXCLUDED_NO_ADOPTION",
        "method_used": "0.24", "method_after": "0.24", "image_calls": 0, "new_model_sources": 0,
        "reused_complete_source_pngs": 3, "fixed_source_pairs": 2, "diagnostic_stack_orders": 4,
        "program_contact_rejections": 0, "program_unknown_pairs": 2, "contact_pass_pairs": 0,
        "new_formal_layers": 0, "new_production_masks": 0, "new_final_characters": 0, "new_animations": 0,
        "AI_visual_review": "Existing Astra actual four-order review, not owner acceptance",
        "owner_acceptance": "NOT_REVIEWED", "legacy_source_verdicts_and_flags_changed": False,
        "limits": ["Envelope overlap cannot certify grip or silhouette contact", "Grasp axis and finger/palm depth remain unknown",
                   "No torso/shoulder/proportion/animation validation", "One shared-weapon SE/F03 case; no success-rate estimate"],
        "next_priority": next_step, "journal_decision": "DeferL043 until next concrete local-occlusion contrast; L042 already introduced rejection limits. All findings retained here."})
    text(BASE / "WORKFLOW.md", """
# R033 原座標手劍接觸排除診斷

文件 ID：LAYER-R033-WORKFLOW｜2026-11-28｜狀態：兩配對 UNKNOWN，0 採用；METHOD 0.24 保留。

1. 讀現行方法、凍結實驗與使用者要求；選既有完整劍與兩份完整臂手，事前拷貝 13 來源並核 hash。不新產圖、不換角色、不解 hold。
2. 固定 v1 契約：SE/F03，兩配對各兩完整層順序，手臂 192 與武器 352 原視窗逆映射；舊 UNKNOWN 和 false 試組權限保留。
3. Astra 事前覆核要求固定護手兩翼範圍、忽略浮點微差。另存 v2，v1 不改；新區域觀測前固定規則。
4. Astra 批准 v2，分別實看三張未改 1254 原圖，標整拳手、整柄尾／握柄／兩護手翼的可見保守外框。手邊界誤差各 6、武器 3 原生像素；這不是掌心或握軸。觀測、提示與限制存 reviews，既有目標曾看過，不稱盲測。
5. 保存觀測並鎖 hash，之後才算。每框依自身 inverse 映到共同 1024，加各自邊界誤差與半個原生像素。兩配對外框分離下界皆 0，均 UNKNOWN_NOT_EXCLUDED；0 拒絕、0 contact PASS。
6. 新透明 1024 畫布只貼完整 2D 部件，NEAREST 固定縮至原 192／352 視窗後貼原座標。完整原 RGBA、三個映射部件及四種疊序保留。不移位 fit、不縮劍或逐骨拉伸；沒有 3D 底像素、身體、正式遮罩或人物。
7. 同一 [400,288,544,432) 讀圖裁窗以 4 倍顯示兩順序；另存未裁全圖與誤差外框。裁窗不參與定位或判準。root 實看兩對；Astra 實看四全圖與讀圖板，具體遮擋差異分項保存。
8. 標準 unittest 100 項通過；隔離工作目錄用原來源與快取觀測重跑，10 分析／PNG 輸出 byte 相同。這不是新增 AI 樣本或人物通過。
9. 沿用同一 viewer，新增 R033-A／B；能看完整部件、兩疊序、共同裁窗、外框、原生觀測與契約。播放與正式合成控制停用；只登定位診斷，產圖／正式合成未開始。recorder 匯入後明確 build 刷新進度。
10. 核舊文圖與凍結資料，封存不代表接受。本輪先不加 L043，等下一輪局部遮擋對照形成可分享實測後合寫，避免重複 L042 已預告的限制。root 提交、推送並讀回遠端。

~~~mermaid
flowchart TD
A["13 來源 hash；零產圖契約"]
B["Astra 修正 v2；保留 v1"]
C["原生區域觀測先鎖定"]
D["原 inverse 與誤差擴框"]
E["兩配對 UNKNOWN；不確認握持"]
F["四疊序與共享 viewer"]
A --> B
B --> C
C --> D
D --> E
E --> F
~~~

改善是固定區域語意、誤差與映射後才作必要排除。外框無法證明指掌包握，完整手或整柄在前也不是八方向通用深度解法。實際覆核見 reviews/astra-final-review.json；下一輪另立契約。
""".replace("~~~", chr(96)*3))
    text(BASE / "STATISTICS.md", """
# R033 統計

| 項目 | 數量／分母 | 判準與限制 |
| --- | --- | --- |
| 產圖呼叫／新模型原圖 | 0／0 | 未呼叫 Luna／image_gen，無生成成功率 |
| 重用完整來源 | 3 PNG | 兩臂手、同一完整劍，非新樣本 |
| 案例／配對 | 1 格／2 配對 | 共用武器，不是獨立 A/B 處理 |
| 原生區域觀測 | 3 | 可見輪廓框，非骨點或握軸 |
| 程式接觸排除 | 0／2 拒絕；2／2 UNKNOWN | 含誤差未分離；沒有 contact PASS |
| 診斷疊序圖 | 4 | 每配對兩順序，非人物候選 |
| AI 最終覆核 | 1 次 | 實看四疊序；與程式同圖不當獨立樣本相加 |
| 使用者檢視／接受 | 0／0 | 尚未由作者審閱 |
| 新正式圖層／遮罩／人物／動畫 | 0／0／0／0 | 歷史 verdict、權限不改 |
| 標準單元測試 | 100 通過 | 93 舊＋7 新規則；不計美術成功 |
| 精確重播 | 10／10 byte 相同 | 同環境、快取觀測，不增加 AI 分母 |

透明原圖及整個部件保留；固定下採樣只為原視窗貼回，無外框 fit。影像遮擋觀察見實際覆核，不能換算整格成功率。
""")
    text(BASE / "ASSESSMENT.md", """
# R033 改善與不足

改善：接觸排除使用事前定義的可見完整部件外框，不借掌心或不可見握軸充當真值。三圖先觀測鎖定，誤差按各自視窗換算；同完整部件兩疊序直接顯示遮擋變化，不需另產四張。

不足：兩個保守外框均未分離，粗框不能確認柄是否穿拳、手指前後與握軸。臂手在前保留屈指輪廓；柄在前蓋住拳中央橫線。兩種順序只證明畫素覆蓋，沒有新局部深度證據。肩甲與身體未加入，人物／動畫仍 0，舊長度 UNKNOWN 不改。

下一輪先固定同視角、可辨前後交界的握持參照，再測後掌→完整原柄→前指。參照看不清就停在導引；不繼續換閉拳重算粗框。具體 Astra 建議及限制在 outcome.json，尚未執行或宣稱成功。

先不新增日誌：L042 已介紹重疊不確認握持。後續若有具體遮擋對照，再從 L043 接續；42 篇及發布狀態保留。
""")
    text(BASE / "REPRODUCE.md", """
# R033 重現

在專案根目錄執行 python -m unittest discover -s tests -v。輸入與觀測由 inputs/source-receipt.json、checks/observation-lock.json 及 C001 核對。

執行 python sprite-layer-lab/evidence/experiments/R033/verify_replay.py，於已忽略 runtime/REPLAY-R033-* 建立隔離目錄，使用既有觀測，不再呼叫 AI。核對 contact-report 及九張未裁分析 PNG，共十輸出。原腳本有輸出存在保護，不覆寫凍結來源。

讀圖板使用微軟正黑體；字型 hash、共同裁窗與倍率存 checks/display-receipt.json。數值不依賴閱讀裁窗或字型。
""")
    save(BASE / "checks/hold-and-source-preservation.json", {"status": "PASS", "copied_and_original_inputs_equal": 13, "hold_bytes_equal": True, "method_0_24_bytes_equal": True, "legacy_flags_changed": False})
    save(BASE / "checks/journal-decision.json", {"decision": "DEFER_UNTIL_DISTINCT_LOCAL_OCCLUSION_RESULT", "existing_posts": 42, "next_id": "L043", "external_posts": 0})
    sys.path.insert(0, str(APP / "tools"))
    from record_workflow_step import record_event
    from build_stage_board import build
    prefix = "evidence/experiments/R033/"
    for key, stage, operation, outputs in [
        ("S02-FIXED-REGISTRATION", "register", "原座標完整部件四疊序，必要外框仍未知", ["checks/contact-report.json", "previews/A-order-reading.png", "previews/B-order-reading.png"]),
        ("S03-DIAGNOSTIC-REVIEW", "frame_review", "既有Astra覆核四診斷圖；握軸與局部前後仍未知", ["reviews/astra-final-review.json", "outcome.json"]),
        ("S04-ARCHIVE-TRIAL", "archive", "封存零產圖診斷；0正式人物或動畫採用", ["WORKFLOW.md", "STATISTICS.md", "outcome.json"])]:
        event = {"event_id": "R033-"+key, "round_id": "R033", "actor": "root", "action": "atk01", "direction": "SE", "frame": "CLIP" if stage == "archive" else "F03",
            "stage": stage, "execution": "DONE", "verdict": "UNKNOWN", "operation": operation, "reason": "AI偏好或交疊不提升舊UNKNOWN與正式權限",
            "inputs": [prefix+"contracts/trial-v2.json", prefix+"checks/observation-lock.json"], "outputs": [prefix+p for p in outputs],
            "checks": [{"name": "projected_contact_envelope", "verdict": "UNKNOWN", "source": prefix+"checks/contact-report.json"}]}
        if stage == "archive": event["archive_scope"] = "TRIAL"
        record_event(APP, event)
    data = build(APP)
    source_path = APP / "evidence/workflows/report-sources.json"
    sources = read(source_path)
    for suffix, name in [("", "WORKFLOW.md"), ("-statistics", "STATISTICS.md"), ("-assessment", "ASSESSMENT.md")]:
        assert not any(v["method"] == "R033"+suffix for v in sources["sources"])
        sources["sources"].append({"method": "R033"+suffix, "source_md": prefix+name})
    source_path.write_bytes((json.dumps(sources, ensure_ascii=False, indent=2)+"\n").encode())
    from build_workflow_report import build as build_report
    build_report(APP)
    for name in ["00_START_HERE.md", "EXPERIMENT_PLAN.md"]:
        (BASE / "checks" / ("before-"+name)).write_bytes((APP / name).read_bytes())
    entry_path = APP / "00_START_HERE.md"
    entry = entry_path.read_text("utf-8").replace("版本0.26", "版本0.27")
    lines = entry.splitlines(keepends=True)
    lines.insert(4, "2026-11-28 R033零產圖接觸排除：兩組原座標完整臂手＋劍，含誤差外框均未分離，2 UNKNOWN／0 contact PASS。四種完整層疊序供讀圖；0正式人物或動畫，舊判定不改。METHOD0.24保留。[同頁看兩種疊序](http://127.0.0.1:8765/viewer/?v=R033#version=R033-A&direction=SE&frame=0&inspection=R033-orders) · [流程](evidence/experiments/R033/WORKFLOW.md) · [統計](evidence/experiments/R033/STATISTICS.md)。\n\n")
    entry_path.write_bytes("".join(lines).encode())
    plan = APP / "EXPERIMENT_PLAN.md"
    plan_text = plan.read_text("utf-8").replace("版本：0.21", "版本：0.22")
    plan_text += "\n## R033接觸排除完成（2026-11-28）\n\n兩配對均UNKNOWN；必要外框未排除不等於握持正確。完整來源、原inverse與四疊序保留，0新圖／人物／動畫。METHOD0.24保留；下一輪先備可辨指柄前後的同視角參照，另立後掌→原柄→前指對照。參照不清即停導引，不反覆重算不可見握軸。L043先待後續有新實測合寫，既有42篇保留。\n"
    plan.write_bytes(plan_text.encode())
    evolution = APP / "evolution.jsonl"
    event = {"event_id": "EV-069", "recorded_at_utc": datetime.now(timezone.utc).isoformat(), "type": "R033_FIXED_CONTACT_ENVELOPES_UNKNOWN_NO_ADOPTION", "method_after": "0.24", "image_calls": 0, "source_pairs": 2, "diagnostic_orders": 4, "new_final_frames": 0, "new_posts": 0, "owner_acceptance": "NOT_REVIEWED", "record": prefix+"outcome.json"}
    assert not any(json.loads(line)["event_id"] == event["event_id"] for line in evolution.read_text("utf-8").splitlines() if line.strip())
    with evolution.open("a", encoding="utf-8") as stream: stream.write(json.dumps(event, ensure_ascii=False)+"\n")
    print(json.dumps({"status": "R033_DOCUMENTED", "runs": len(data["runs"]), "warnings": len(data["warnings"]), "new_posts": 0}))


if __name__ == "__main__":
    main()
