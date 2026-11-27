"""Record actual failures, retain the complete baselines and advance method interpretation."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
read = lambda p: json.loads(p.read_text("utf-8-sig"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def text(path, value):
    with path.open("x", encoding="utf-8") as stream: stream.write(value.strip()+"\n")


def main():
    report = read(BASE / "checks/occlusion-report.json")
    assert report["reference_control"]["actual_overlap_pixels"] == 1732
    assert report["target_uncertainty_changed_pixels"] == 153
    assert sha(APP / "METHOD.md") == sha(BASE / "inputs/METHOD-used.snapshot.md")
    save(BASE / "reviews/astra-final-review.json", {"archive_allowed": True,
        "source": "Actual existing /root/astra_art_review final native-image response; root transcription",
        "actual_images_seen": "Target comparison,3scenario reading panel,known-support control and all3complete1024 target PNGs",
        "original_and_copy_hashes_verified": 18, "cached_observations_byte_equal": True,
        "mechanical_control": "PASS_COMPOSITOR_ONLY;1732overlap/1732mutantchanges;both formulaerrors0LSB",
        "target_partition_verdicts": {
            "inner": {"verdict": "FAIL_PARTITION_ARTIFICIAL_SEAMS", "evidence": "深柄穿過拳面，將屈指切成窄條；護手及柄尾清楚但指腹連續性破壞最明顯"},
            "nominal": {"verdict": "FAIL_PARTITION_ARTIFICIAL_SEAMS", "evidence": "膚色增加，柄色仍在連續指腹內形成斜切；掌側長柄新交界無原手輪廓支持"},
            "outer": {"verdict": "FAIL_PARTITION_UNSUPPORTED_BOUNDARY", "evidence": "上方指形較近基準，但護手附近和下指腹交界仍隨半徑變，切口較小不支持分割"}},
        "method_interpretation_approved": "FRONT/BACK each require visible interface evidence; UNKNOWN complement is not known rear palm. Preserve original order in unknown areas only as a labeled baseline.",
        "R034_preserved": "Stopped,0overlap,targetNOT_RUN", "actual_grasp_axis": "UNKNOWN", "finger_palm_depth": "UNKNOWN", "owner_acceptance": "NOT_REVIEWED"})
    save(BASE / "outcome.json", {"id": "R035-OUTCOME", "status": "COMPOSITOR_CONTROL_SUPPORTED_ALL_PARTITIONS_REJECTED",
        "method_used": "0.24", "method_after": "0.25", "image_calls": 0, "new_model_sources": 0,
        "reference_control_cases": 1, "reference_control_actual_overlap_pixels": 1732, "source_cases": 1,
        "target_boundary_scenarios": 3, "program_mechanical_supported_scenarios": 3, "AI_rejected_partitions": 3,
        "owner_rejected_or_accepted": 0, "new_formal_layers": 0, "new_final_characters": 0, "new_animations": 0,
        "new_posts_planned": ["L043"], "legacy_verdicts_and_source_flags_changed": False, "owner_acceptance": "NOT_REVIEWED",
        "limits": ["OneSE/F03/source pair;3scenarios from one cached annotation", "Reference not same camera as target", "Control validates source-over math, not anatomy",
            "Nominal changes381pixels; no changes outside actual524pixel overlap does not certify inner region", "Actual grasp axis,depth and source proportions remainUNKNOWN"],
        "next_priority": "Keep whole-hand-front as review baseline. For next bounded image trial, preserve complete original sword and coordinates as contact context and request a continuous hand/grip region; do not convert partial finger cores into a whole occluder. Establish visible interfaces before any FRONT/BACK mask, UNKNOWN stays explicit. New generation needs separate reviewed packet/hold proof."})
    text(BASE / "WORKFLOW.md", """
# R035 半透明控制通過，前指核心分割退回

文件 ID：LAYER-R035-WORKFLOW｜2026-11-28｜狀態：機械控制有支持，三分割退回；METHOD0.24使用後演化0.25。

1. 從R034凍結停止結果另立新契約，18輸入hash固定。保持原alpha，不將251–254改成255，不回寫R034。
2. 原參照與SE視角不同，只驗參照自身的已知遮擋控制。重用R034已鎖的兩圖觀測，非新AI標點或盲測；原手A在看mask前已固定，不改選B。
3. 固定1LSB公式上限、原測試條半徑6、原指腹核心與三種邊界情境。Astra審閱18來源，要求實際消費的觀測直接核cached hash；新增此assert，修改前程式以原hash精確重建保存history。
4. 驗cached與consumed觀測byte相同，再鎖contract、driver及公式hash。沒有在看結果後改座標或半徑。
5. 以原alpha合成已知紫條；獨立float預乘source-over算預期。1732px真重疊、反序1732px可見差異，兩序公式最大誤差0LSB，通過事前1LSB界限。正序原RGBA不相同是新增底條透過原alpha的預期結果，另欄保留，非原圖修正。
6. 空交集兩序可見相同，零alpha下RGB可能不同而不算可見差異。二值mask255只是選取，來源皮膚alpha仍251–254，舊opaque檔名已明列新意義。
7. 同原生mask與原RGBA以NEAREST回原192/352視窗和座標，完整臂手／武器不動。inner、nominal、outer三情境均保存前／後部件、原生mask及完整1024診斷。這不是三張新模型圖。
8. 完整arm可精確重組，兩個R033基準byte相同。相對整手在前改455／381／302px，均在524px實際重疊內；內外情境相差153px。局部保護通過不保證局部畫對。
9. root實看對照與控制；Astra實看三完整target、讀圖板及控制，逐一指出指腹斜切、窄條及無輪廓支持的新交界，三分割均不採用。舊握軸、深度、臂長UNKNOWN及false權限不改。
10. 111標準測試通過；隔離目錄以同來源與cached觀測重跑，26份分析／PNG精確相同。非新AI重複或人物成功。
11. 沿用原viewer呈現R034無效控制、R035兩基準／三敏感性／完整部件／mask／控制；正式合成與連播停用。匯入recorder後明確build刷新。研究流程有MD及同一HTML流程圖。
12. 方法0.25採研究規則：core不等於完整遮擋者，UNKNOWN補集不能當後掌；FRONT/BACK需各有可見交界依據。新人物／動畫0。這次有具體分割失敗與控制教訓，與R034合寫L043六卡，維持草稿。

~~~mermaid
flowchart TD
A["R034停止結果與18來源"]
B["新alpha-aware契約；cache核hash"]
C["真重疊1732px；公式誤差0"]
D["同部件三種核心mask"]
E["機械重組通過；指腹產生接縫"]
F["三分割退回；0.25規則與L043"]
A --> B
B --> C
C --> D
D --> E
E --> F
~~~
""".replace("~~~", chr(96)*3))
    text(BASE / "STATISTICS.md", """
# R034／R035 統計界線

| 項目 | R034 | R035 | 分母與含義 |
| --- | --- | --- | --- |
| 產圖呼叫／模型新原圖 | 0／0 | 0／0 | 生成成功率不適用 |
| 參照控制案例 | 1無效 | 1計算有支持 | 同參照，非兩獨立人物 |
| 已知條重疊／反序差異 | 0／0 | 1732／1732px | 控制敏感性，不是人物品質 |
| 程式遇到問題 | gate拒絕1 | 機械失敗0 | R034目標因此停止；不加總成生成失敗 |
| target診斷 | 0執行／3預定 | 3情境／1案例 | 來自同一份cached標註 |
| 程式重組／範圍檢查 | NOT_RUN | 3／3支持 | 內部錯誤仍可能存在 |
| AI可見分割缺陷 | NOT_RUN | 3／3退回 | 內縮、原核心、外擴，非獨立圖樣本 |
| 實際使用者檢視／接受 | 0／0 | 0／0 | AI不代替人工美術接受 |
| 新正式圖層／遮罩／人物／動畫 | 0／0／0／0 | 0／0／0／0 | 診斷部件和mask另存，不算正式成果 |
| 標準測試 | 107通過 | 111通過 | 不是美術成功分母 |
| 精確重播 | NOT_RUN | 26／26 | 同環境與cached觀測，無新呼叫 |

R035三情境對整手在前差455／381／302共同1024畫布pixel，對整劍在前差60／134／213；差異都在524px部件重疊內。inner對outer差153px。完整原劍和原alpha保留；參照positive與原RGBA不相同有記錄，不以變成不透明隱瞞。

R034的原生觀測是2圖10個核心多邊形。R035直接byte重用，fresh標點0；同一Astra做新契約及最終文圖覆核，程式和AI同圖發現不當獨立樣本相加。
""")
    text(BASE / "ASSESSMENT.md", """
# R035 改善與不足

控制改善：先確認實際region alpha，而非只看整圖extrema；保留sourcealpha，以獨立source-over預期驗有重疊的正反例。R034不適用的opaque控制保留失敗，R035只證明計算和測試敏感性。

分割不足：核心不是完整前指皮膚，把其餘區域一律放到柄後會在連續指腹內切出新邊界。擴4px只縮小切口，沒有新增前後深度證據；三種均退回，不挑最好看者採用。

保留既有整手在前基準，不宣稱已正確握持或臂長通過。未來FRONT與BACK都要可見交界依據，UNKNOWN保留原排序只作基準。較多層數只有在資訊更完整時才有價值，本輪不能證明三層優於兩層。

下一個具體產圖試驗應給同位完整劍作握持上下文，保留連續手指與掌面，不從不完整內區反推後掌。另立有界Luna封包和hold證明後才執行，先確認可見接觸與原位握柄，再談整人物和八方向。
""")
    text(BASE / "REPRODUCE.md", """
# R035 重現

根目錄執行 python -m unittest discover -s tests -v。執行 python sprite-layer-lab/evidence/experiments/R035/verify_replay.py，使用隔離runtime/REPLAY-R035-*及cached原觀測，比對26分析／PNG輸出。保持原資料不覆寫；不重新呼叫AI。

參照控制舊檔名reference-opaque-core-mask.png在R035實際表示來源alpha>0的指腹核心二值選取。二值mask255不代表來源alpha255。原R034同名檔確實alpha255過濾而全空，兩輪定義分別記錄。
""")
    history = BASE / "history/before-authority-update"; history.mkdir(parents=True)
    for name in ["METHOD.md", "00_START_HERE.md", "EXPERIMENT_PLAN.md"]: shutil.copyfile(APP / name, history / name)
    method_path = APP / "METHOD.md"; method = method_path.read_text("utf-8").replace("版本：0.24", "版本：0.25", 1)
    method += """

## 0.25 遮擋核心、未知補集與透明度控制（R034～R035）

R034事前以alpha255核心作已知遮擋控制，但實際指腹核心參照251–254、target252–254，兩者255為0。整圖有255不代表指定區不透明；控制交集0按契約停止，人物NOT_RUN，舊結果不回寫。R035另立契約保留alpha，以獨立預乘source-over公式驗1732px真重疊正反例，兩序最大誤差0LSB。控制只支持計算，不認證手指、握持或人物；新增已知底條透過半透明原alpha的可見改變必須保留解釋，不能把原alpha壓255去追求原RGBA等值。二值mask的255與來源alpha的255分別記錄。

可見指腹核心只表示內區，不等於完整前景遮擋者。R035的核心內縮／原形／外擴三情境均在連續指腹產生新切口，全部退回；不得把核心補集自動當後掌。後續FRONT、BACK、UNKNOWN三態中，前與後都需各有可見交界或獨立深度依據，未知區保持原疊序時須標成基準，而不是正確後掌。無法取得完整輪廓時保留整部件或共同生成接觸區，圖層數不預設越多越好。

驗證遮擋程式需要真的相疊的已知正例和能在預定範圍顯露錯誤的反序控制；無重疊的逐像素重組相同不證明遮擋能力。alpha0的隱藏RGB差異不得冒充可見層序敏感性。原始RGBA與數值差異仍完整保留。

程式精確重組與差異侷限只支持機械維度：R035三情境均在524px部件重疊內、arm可精確重組，AI仍分別退回可見分割。統計將控制、生成、標註、mask情境、機械、AI與使用者接受分開。舊臂長／握軸UNKNOWN及正式來源權限不變；本節沒有新人物、八方向動畫或美術接受。

來源：[R034停止流程](evidence/experiments/R034/WORKFLOW.md)、[局部alpha](evidence/experiments/R034/checks/foreground-core-alpha.json)、[R035流程](evidence/experiments/R035/WORKFLOW.md)、[對照數值](evidence/experiments/R035/checks/occlusion-report.json)、[實際覆核](evidence/experiments/R035/reviews/astra-final-review.json)。
"""
    method_path.write_bytes(method.encode())
    shutil.copyfile(method_path, BASE / "inputs/METHOD-after-0.25.snapshot.md")
    save(BASE / "checks/method-evolution.json", {"method_used": "0.24", "before_sha256": sha(BASE / "inputs/METHOD-used.snapshot.md"), "method_after": "0.25", "after_sha256": sha(BASE / "inputs/METHOD-after-0.25.snapshot.md"), "snapshot_after_analysis": True, "adopted": "Research interpretation and rejection rule only, no new artwork"})
    entry = APP / "00_START_HERE.md"; content = entry.read_text("utf-8").replace("版本0.27", "版本0.28").replace("目前方法見METHOD0.24", "目前方法見METHOD0.25")
    lines = content.splitlines(keepends=True)
    lines.insert(4, "2026-11-28 R034因alpha255核心交集0停止；R035另立透明度控制，真重疊1732px／公式誤差0，人物三種核心分割皆造成接縫而退回。METHOD0.25採未知補集不能當後掌；0新產圖／人物／動畫，原整手基準保留。[同頁看分割對照](http://127.0.0.1:8765/viewer/?v=R035#version=R035-DIAG&direction=SE&frame=0&inspection=R035-compare) · [流程](evidence/experiments/R035/WORKFLOW.md) · [統計](evidence/experiments/R035/STATISTICS.md)。\n\n")
    entry.write_bytes("".join(lines).encode())
    plan = APP / "EXPERIMENT_PLAN.md"; content = plan.read_text("utf-8").replace("版本：0.22", "版本：0.23", 1).replace("目前方法來源：[METHOD.md](METHOD.md) 0.24", "目前方法來源：[METHOD.md](METHOD.md) 0.25")
    content += "\n## R034／R035完成與下一輪（2026-11-28）\n\nR034控制停止／target未執行；R035已知控制支持計算，但三種前指核心分割退回。METHOD0.25只採研究判讀規則，舊來源UNKNOWN保留。L043可合寫實測教訓。下一輪擬以原完整劍作同位握持上下文產連續手掌／屈指接觸區，避免核心補集推後掌；需另定Luna有界封包及hold proof，尚未執行。先驗可見握持與原位柄，再擴完整人物與新八方向。\n"
    plan.write_bytes(content.encode())
    sys.path.insert(0, str(APP / "tools"))
    from record_workflow_step import record_event
    from build_stage_board import build
    for key, stage, verdict, outputs in [
        ("S02-ALPHA-CONTROL", "guide", "PASS", ["checks/occlusion-report.json", "previews/control-reading.png"]),
        ("S03-PARTITION-DIAGNOSTIC", "register", "FAIL", ["previews/target-comparison-reading.png", "previews/boundary-sensitivity-reading.png"]),
        ("S04-VISUAL-REVIEW", "frame_review", "FAIL", ["reviews/astra-final-review.json", "outcome.json"]),
        ("S05-ARCHIVE", "archive", "FAIL", ["WORKFLOW.md", "STATISTICS.md", "outcome.json"])]:
        prefix = "evidence/experiments/R035/"
        event = {"event_id": "R035-"+key, "round_id": "R035", "actor": "root", "action": "atk01", "direction": "SE", "frame": "CLIP" if stage=="archive" else "F03", "stage": stage,
            "execution": "DONE", "verdict": verdict, "operation": "透明度控制有支持，前指核心三分割退回；正式人物0", "reason": "機械驗證不代替可見指腹連續性或使用者接受",
            "inputs": [prefix+"contracts/trial-v1.json", prefix+"checks/observation-lock.json"], "outputs": [prefix+name for name in outputs],
            "checks": [{"name": "compositor_control" if stage=="guide" else "visible_partition", "verdict": verdict, "source": prefix+("checks/occlusion-report.json" if stage=="guide" else "reviews/astra-final-review.json")}]}
        if stage=="archive": event["archive_scope"] = "TRIAL"
        record_event(APP, event)
    data = build(APP)
    manifest_path = APP / "evidence/workflows/report-sources.json"; manifest = read(manifest_path)
    for number in [34,35]:
        for suffix,name in [("", "WORKFLOW.md"), ("-statistics","STATISTICS.md"), ("-assessment","ASSESSMENT.md")]:
            manifest["sources"].append({"method": f"R{number:03d}"+suffix, "source_md": f"evidence/experiments/R{number:03d}/"+name})
    manifest_path.write_bytes((json.dumps(manifest,ensure_ascii=False,indent=2)+"\n").encode())
    from build_workflow_report import build as build_report
    build_report(APP)
    evolution = APP / "evolution.jsonl"
    for event_id, kind, record in [("EV-070", "R034_OPAQUE_CONTROL_ABORTED_TARGET_NOT_RUN", "R034"), ("EV-071", "R035_COMPOSITOR_SUPPORTED_PARTITIONS_REJECTED_METHOD025", "R035")]:
        event = {"event_id": event_id, "recorded_at_utc": datetime.now(timezone.utc).isoformat(), "type": kind, "method_after": "0.24" if record=="R034" else "0.25", "image_calls": 0, "new_final_frames": 0, "owner_acceptance": "NOT_REVIEWED", "record": f"evidence/experiments/{record}/outcome.json"}
        assert not any(json.loads(line)["event_id"]==event_id for line in evolution.read_text("utf-8").splitlines() if line.strip())
        with evolution.open("a",encoding="utf-8") as stream: stream.write(json.dumps(event,ensure_ascii=False)+"\n")
    print(json.dumps({"status": "R034_R035_DOCUMENTED_METHOD025", "runs": len(data["runs"]), "warnings": len(data["warnings"])}))


if __name__ == "__main__": main()
