"""R023 source diagnostics in the existing viewer; no final character images."""
from pathlib import Path
import hashlib
import json
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rel = lambda p: "../" + p.relative_to(APP).as_posix()


def main():
    font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 20)
    board = Image.new("RGBA", (1050, 800), "#eef2ef")
    draw = ImageDraw.Draw(board)
    paths = [("Guide／固定RIGHT", BASE / "inputs/01-A-isolated-target1024.png")]
    paths += [(g + "／失敗完整來源", BASE / "attempts" / f"R023-SE-F03-RIGHT-{g}-A01/raw.png") for g in "AC"]
    for i, (label, path) in enumerate(paths):
        image = Image.open(path).convert("RGBA").resize((1254, 1254), Image.Resampling.NEAREST)
        bg = Image.new("RGBA", image.size, "#007f7f")
        bg.alpha_composite(image)
        crop = bg.crop((380, 130, 700, 850))
        board.alpha_composite(crop, (i * 350 + 15, 45))
        draw.text((i * 350 + 15, 10), label, font=font, fill="#203e43")
        if i:
            dest = BASE / "previews" / ("AC"[i - 1] + "-source-same-window.png")
            assert not dest.exists()
            crop.save(dest)
    draw.text((15, 773), "共同1254裁窗[380,130,700,850)，無回圖部件fit、修圖或定位。", font=font, fill="#203e43")
    output = BASE / "previews/guide-A-C-same-window.png"
    assert not output.exists()
    board.save(output)
    file = APP / "viewer/catalog.json"
    before = file.read_bytes()
    catalog = json.loads(before)
    assert not any(v["id"].startswith("R023-") for v in catalog["versions"])
    baseline = next(v for v in catalog["versions"] if v["id"] == "R016-V002")
    phase = next(f for f in baseline["directions"]["SE"]["frames"] if f["id"] == "F03")
    for group in "AC":
        job = BASE / "attempts" / f"R023-SE-F03-RIGHT-{group}-A01"
        target = BASE / "inputs" / ("01-A-isolated-target1024.png" if group == "A" else "01-C-target-with-body1024.png")
        frame = {"id": "F03", "phase": "過頭準備／完整來源未採用", "duration_ms": 140,
            "image": rel(job / "raw.png"), "source_only": True,
            "primary_label": "原始完整部件／來源比例失敗，沒有最終合成",
            "verdict": "FAIL_SOURCE_SCALE", "note": "右手可見形態有支持，臂鏈與柄長仍未過；不縮放raw補救。",
            "layers": [{"id": "RIGHT_COMPLETE", "label": "完整右臂／手／劍原始來源", "image": rel(job / "raw.png"), "sha256": sha(job / "raw.png")}],
            "diagnostics": [{"id": "R023-pair", "label": "Guide／新A／C同窗對照", "image": rel(output)},
                {"id": "R023-inputs", "label": "實際輸入與新增BODY mask／非結果", "image": rel(BASE / "previews/input-A-C-and-added-mask.png")},
                {"id": "R023-target", "label": "本組主目標／3D輸入，非成品", "image": rel(target)},
                {"id": "R023-backgrounds", "label": "原始alpha三底／未清理", "image": rel(BASE / "previews" / f"{group}-raw-three-backgrounds.png")}],
            "sources": [{"label": label, "path": rel(path)} for label, path in [
                ("逐步工作流程", BASE / "WORKFLOW.md"), ("凍結契約", BASE / "contracts/trial-v2.json"),
                ("實際工具封包", job / "tool-packet.json"), ("真實執行與模型配置", job / "selected-execution-evidence.json"),
                ("估點與未知", BASE / "reviews" / f"astra-{group}-observations.json"),
                ("投影量測", BASE / "checks/geometry-report.json"), ("後見刃柄比診斷", BASE / "checks/weapon-ratio-diagnostic.json")]],
            "scene_mesh": phase.get("scene_mesh"), "motion_reference": phase.get("motion_reference")}
        catalog["versions"].append({"id": "R023-" + group,
            "label": "R023 " + group + (" · 獨立目標＋身體參考" if group == "A" else " · 主目標也加入灰身體"),
            "artifact_kind": "MODEL_COMPONENT_SOURCE", "status": "REJECTED_SOURCE_NO_COMPOSITE", "review_ready": False,
            "owner_acceptance": "NOT_REVIEWED", "record": rel(BASE / "WORKFLOW.md"),
            "models": {"orchestrator": "gpt-6-luna（實際turn配置）", "tool": "image_gen__imagegen", "image_model": None, "note": "兩張source、0新正式合成；影像底層未揭露。"},
            "note": "同一格各一次，C只有主圖新增灰BODY；兩張均退回，沒有新動畫。",
            "directions": {"SE": {"status": "FAIL_SOURCE_SCALE", "playback_allowed": False,
                "sequence_label": "單格原始來源／未採用，未製作連播", "note": "此處是失敗來源，沒有新最終人物。", "frames": [frame]}}})
    with (BASE / "checks/catalog-before-R023.json").open("xb") as stream:
        stream.write(before)
    file.write_bytes((json.dumps(catalog, ensure_ascii=False, indent=2) + "\n").encode())
    print(json.dumps({"source_entries": ["R023-A", "R023-C"], "new_final_frames": 0}))


if __name__ == "__main__":
    main()
