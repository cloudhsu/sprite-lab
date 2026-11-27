"""Retain the real-data control refusal without retroactively changing criteria."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text("utf-8-sig"))


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def main():
    failure = read(BASE / "checks/control-failure.json")
    assert failure["target_execution"] == "NOT_RUN"
    assert not list((BASE / "previews").glob("*three-layer*"))
    alpha = read(BASE / "checks/foreground-core-alpha.json")
    assert all(v["alpha255_pixels"] == 0 for v in alpha["regions"])
    save(BASE / "outcome.json", {"id": "R034-OUTCOME", "status": "ABORTED_REFERENCE_CONTROL_NO_REAL_OVERLAP",
        "method_used": "0.24", "method_after": "0.24", "image_calls": 0, "new_model_sources": 0,
        "reference_control_cases": 1, "invalid_or_insensitive_controls": 1, "reference_overlap_pixels": 0,
        "target_partitions_executed": 0, "target_partition_verdict": "NOT_RUN", "new_final_characters": 0, "new_animations": 0,
        "owner_acceptance": "NOT_REVIEWED", "old_source_verdicts_changed": False,
        "finding": "Reference finger cores alpha251..254, target cores252..254; neither has255. Globalalpha extrema include255elsewhere and cannot certify interior opacity.",
        "next": "New separately preregistered alpha-aware compositor control using unchanged source alpha and independent source-over algebra, rather than changing this trial or flattening artwork."})
    docs = {
        "WORKFLOW.md": "# R034 可見前指拆分：控制條件停止\n\n文件 ID：LAYER-R034-WORKFLOW｜2026-11-28｜狀態 ABORTED；人物對照 NOT_RUN。\n\n1. 核對12來源hash、方法0.24、既有hold及Astra參照適用性。參照只作自身指柄拓樸控制，不是SE同視角真值。\n2. 事前固定契約、已知測試條半徑6px、前指核心alpha255條件、正反疊序與無重疊負控制；控制無有效重疊就停人物拆分。\n3. Astra審契約與來源，分別觀測參照五核心多邊形與原手五核心、多處UNKNOWN。保存實際提示、觀測並鎖hash；未看新結果後改多邊形。\n4. 輸出參照控制圖與核心遮罩，但opaque交集為0，正反疊序無可見差異；correct重組相同不能證明遮擋。程式於事前gate拒絕並停止，人物三種遮罩均未執行。\n5. 保留AssertionError的數值與說明。整個PowerShell最後因後續unittest成功而exit0，不能拿shell總exit0當實驗成功。\n6. 查實際原圖：指腹核心參照alpha251至254、原手252至254，兩者alpha255均0。整圖alpha有255在其他位置，因此只看extrema不足。\n7. 107標準unittest通過，代表合成器的已知合成案例通過，沒有否定實圖gate失敗。原RGBA、條件、多邊形、未知及所有已產控制圖保留。\n8. 封存本輪停止結果。R035另立alpha-aware控制，保留原alpha並以獨立source-over公式驗結果；不回改R034為通過，0人物／動畫。\n\n~~~mermaid\nflowchart TD\nA[\"12來源與事前契約\"]\nB[\"Astra核心觀測先鎖定\"]\nC[\"alpha255交集為0\"]\nD[\"控制無敏感性；人物停止\"]\nE[\"保留失敗；另立alpha-aware契約\"]\nA --> B\nB --> C\nC --> D\nD --> E\n~~~\n",
        "STATISTICS.md": "# R034 統計\n\n- 產圖呼叫0、新模型原圖0；重用參照1、完整臂手1、完整劍1。\n- 原生觀測2圖、10個前指核心多邊形，來自同一既有Astra，非新產圖樣本。\n- 參照控制案例1，因有效重疊0而無效／不敏感1；不是模型人物生成失敗。\n- 人物對照0執行／3預定；正式圖層、人物、動畫、使用者接受均0。\n- 107項標準測試通過；程式實圖控制gate拒絕1次。測試與實圖結果各自保留。\n- 正反控制圖均與原圖可見相同；不能將此計為兩次美術成功。零alpha隱藏RGB的差異另欄，不算可見疊序變化。\n",
        "ASSESSMENT.md": "# R034 改善與不足\n\n改善：用真重疊反例檢查，攔住沒有遮擋敏感性的控制；保存停止及NOT_RUN，沒有用單元測試或shell exit0冒充實圖成功。\n\n不足：事前要求alpha255不適用本輪既有指腹核心。整圖extrema有255不能代表所用部位不透明。此發現不授權改alpha、裁掉指頭或放寬本輪條件。\n\n下一輪改的是新控制的正確性定義：保留實際透明度，獨立計算已知圖層source-over的預期結果。參照在新控制只驗計算，並不增加人物握持真值。舊長度及深度UNKNOWN保留。\n"}
    for name, content in docs.items():
        with (BASE / name).open("x", encoding="utf-8") as stream: stream.write(content.replace("~~~", chr(96)*3))
    panel = Image.new("RGBA", (1000, 750), "#edf2ef"); draw = ImageDraw.Draw(panel)
    font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 23)
    for i, (name, label) in enumerate([("correct", "正序控制"), ("wrong-order", "反序控制／沒有顯露測試條")]):
        source = Image.open(BASE / "previews" / ("reference-"+name+".png")).convert("RGBA")
        bg = Image.new("RGBA", source.size, "#007f7f"); bg.alpha_composite(source)
        panel.alpha_composite(bg.crop((90,90,380,450)).resize((435,540), Image.Resampling.NEAREST), (25+i*500, 60))
        draw.text((25+i*500, 20), label, font=font, fill="#203e43")
    draw.text((25, 630), "有效重疊 0：兩圖相同不算遮擋通過。人物拆分未執行。", font=font, fill="#203e43")
    draw.text((25, 675), "前指核心 alpha251–254，並非255；原圖與判準均保留。", font=font, fill="#203e43")
    panel.save(BASE / "previews/insensitive-control-reading.png")
    catalog_path = APP / "viewer/catalog.json"; before = catalog_path.read_bytes(); catalog = json.loads(before)
    assert not any(v["id"] == "R034-CONTROL" for v in catalog["versions"])
    rel = lambda p: "../"+p.relative_to(APP).as_posix()
    frame = {"id": "F03", "duration_ms": 140, "phase": "控制試驗停止；人物未執行",
        "image": rel(BASE / "previews/insensitive-control-reading.png"), "source_only": True, "primary_label": "無有效重疊的控制／非人物成果",
        "verdict": "FAIL_OR_INSENSITIVE", "note": "alpha255交集0；原圖重組相同不能驗遮擋。", "layers": [],
        "diagnostics": [{"id": "R034-source", "label": "未改參照原圖", "image": rel(BASE / "inputs/reference-grip.png")}, {"id": "R034-mask", "label": "事前條件留下的opaque核心遮罩／全空", "image": rel(BASE / "masks/reference-opaque-core-mask.png")}],
        "sources": [{"label": name, "path": rel(BASE / name)} for name in ["WORKFLOW.md", "STATISTICS.md", "checks/control-failure.json", "checks/foreground-core-alpha.json"]]}
    catalog["versions"].append({"id": "R034-CONTROL", "label": "R034 · 控制無有效重疊／人物未執行", "status": "ABORTED_CONTROL",
        "artifact_kind": "FAILED_COMPOSITOR_CONTROL_NOT_CHARACTER", "review_ready": False, "owner_acceptance": "NOT_REVIEWED", "record": rel(BASE / "WORKFLOW.md"),
        "models": {"tool": "OFFLINE_CONTROL", "image_model": None, "note": "0產圖，舊來源alpha原樣保留。"},
        "directions": {"SE": {"status": "CONTROL_ONLY", "playback_allowed": False, "frames": [frame]}}})
    with (BASE / "checks/catalog-before-R034.json").open("xb") as stream: stream.write(before)
    catalog_path.write_bytes((json.dumps(catalog, ensure_ascii=False, indent=2)+"\n").replace("\n", "\r\n").encode())
    sys.path.insert(0, str(APP / "tools"))
    from record_workflow_step import record_event
    from build_stage_board import build
    for key, stage, execution, output in [("S02-CONTROL-STOP", "guide", "STOPPED", "checks/control-failure.json"), ("S03-ARCHIVE", "archive", "DONE", "outcome.json")]:
        event = {"event_id": "R034-"+key, "round_id": "R034", "actor": "root", "action": "atk01", "direction": "SE", "frame": "CLIP" if stage=="archive" else "F03",
            "stage": stage, "execution": execution, "verdict": "FAIL", "operation": "保存有效重疊0的控制失敗，人物三種拆分NOT_RUN", "reason": "依事前停止條件，不改alpha或多邊形過關",
            "inputs": ["evidence/experiments/R034/contracts/trial-v1.json"], "outputs": ["evidence/experiments/R034/"+output], "checks": [{"name": "control_overlap", "verdict": "FAIL", "value": 0, "source": "evidence/experiments/R034/checks/control-failure.json"}]}
        if stage == "archive": event["archive_scope"] = "TRIAL"
        record_event(APP, event)
    build(APP)
    checkpoint = BASE / "checkpoints/C001"; checkpoint.mkdir(parents=True)
    files = [{"path": p.relative_to(BASE).as_posix(), "sha256": sha(p), "bytes": p.stat().st_size} for p in sorted(BASE.rglob("*")) if p.is_file() and "__pycache__" not in p.parts and "checkpoints" not in p.relative_to(BASE).parts]
    save(checkpoint / "inventory.json", {"id": "R034-C001", "status": "FROZEN_ABORTED_CONTROL", "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "image_calls": 0, "target_partitions_executed": 0, "new_final_frames": 0, "owner_acceptance": "NOT_REVIEWED", "files": files, "corrections": "Append amendment, never rewrite source"})
    print(json.dumps({"status": "R034_ABORT_FROZEN", "files": len(files), "inventory_sha256": sha(checkpoint / "inventory.json")}))


if __name__ == "__main__":
    main()
