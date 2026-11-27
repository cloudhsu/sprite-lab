"""Expose rejected complete sources in the existing viewer, never as final art."""
from pathlib import Path
import hashlib
import json
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
FONT = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 20)


def save_image(path, image):
    if path.exists():
        raise FileExistsError(path)
    image.save(path)


def main():
    box = (380, 130, 700, 850)
    images = [("Guide／只作投影控制", BASE / "inputs/01-complete-RIGHT-target1024.png")]
    images += [(g + "／原始完整部件，未採用", BASE / "attempts" / f"R022-SE-F03-RIGHT-{g}-A01/raw.png") for g in "AB"]
    board = Image.new("RGBA", (1050, 800), "#eef2ef")
    draw = ImageDraw.Draw(board)
    for i, (label, path) in enumerate(images):
        image = Image.open(path).convert("RGBA")
        normalized = image.resize((1254, 1254), Image.Resampling.NEAREST)
        bg = Image.new("RGBA", normalized.size, "#007f7f")
        bg.alpha_composite(normalized)
        crop = bg.crop(box)
        board.alpha_composite(crop, (i * 350 + 15, 45))
        draw.text((i * 350 + 15, 10), label, font=FONT, fill="#203e43")
        if i:
            save_image(BASE / "previews" / ("AB"[i - 1] + "-component-same-window.png"), crop)
    draw.text((15, 773), "共同1254畫布裁窗 [380,130,700,850)，1:1；無部件縮放、對位或修圖。", font=FONT, fill="#203e43")
    save_image(BASE / "previews/guide-A-B-same-window.png", board)

    catalog_path = APP / "viewer/catalog.json"
    before = catalog_path.read_bytes()
    catalog = json.loads(before)
    assert not any(v["id"].startswith("R022-") for v in catalog["versions"])
    baseline = next(v for v in catalog["versions"] if v["id"] == "R016-V002")
    reference = next(f for f in baseline["directions"]["SE"]["frames"] if f["id"] == "F03")
    rel = lambda path: "../" + path.relative_to(APP).as_posix()
    for group in "AB":
        job = BASE / "attempts" / f"R022-SE-F03-RIGHT-{group}-A01"
        frame = {"id": "F03", "phase": "過頭準備／完整來源未採用", "duration_ms": 140,
            "image": rel(job / "raw.png"), "source_only": True,
            "primary_label": "原始完整部件／來源失敗，無最終合成",
            "verdict": "FAIL_SOURCE_SCALE／右手形態有支持",
            "note": "兩組臂鏈與柄長都過大；完整raw保留，未縮放修復或貼入人物。",
            "layers": [{"id": "RIGHT_COMPLETE", "label": "完整右臂／手／劍原圖", "image": rel(job / "raw.png"), "sha256": hashlib.sha256((job / "raw.png").read_bytes()).hexdigest()}],
            "diagnostics": [
                {"id": "R022-pair", "label": "共同裁窗：Guide／A／B，未定位", "image": rel(BASE / "previews/guide-A-B-same-window.png")},
                {"id": "R022-raw-bg", "label": "原始alpha三底／未清理", "image": rel(BASE / "previews" / f"{group}-raw-three-backgrounds.png")},
                {"id": "R022-target", "label": "固定完整部件目標／3D導引", "image": rel(BASE / "inputs/01-complete-RIGHT-target1024.png")},
                {"id": "R022-body", "label": "B額外輸入／灰色身體上下文，未貼入結果", "image": rel(BASE / "inputs/04-neutral-body-context1024.png")},
                {"id": "R022-line", "label": "本格線稿／導引", "image": "../evidence/experiments/R015/guides/SE/F03/lineart.png"}],
            "sources": [{"label": label, "path": rel(path)} for label, path in [
                ("逐步流程與去留", BASE / "WORKFLOW.md"), ("實際作者提示詞", job / "prompt.txt"),
                ("實際工具呼叫程式與模型配置", job / "selected-execution-evidence.json"),
                ("原圖估點／不確定性", BASE / "reviews" / f"astra-{group}-observations.json"),
                ("幾何與整片平移殘差", BASE / "checks/geometry-report.json")]],
            "scene_mesh": reference.get("scene_mesh"), "motion_reference": reference.get("motion_reference")}
        entry = {"id": "R022-" + group, "label": "R022 " + group + (" · 無額外身體參考" if group == "A" else " · 額外同座標灰身體"),
            "artifact_kind": "MODEL_COMPONENT_SOURCE", "status": "REJECTED_SOURCE_NO_COMPOSITE", "review_ready": False,
            "owner_acceptance": "NOT_REVIEWED", "record": rel(BASE / "WORKFLOW.md"),
            "models": {"orchestrator": "gpt-6-luna（turn_context配置已讀回）", "tool": "image_gen__imagegen", "image_model": None, "note": "provider實際模型未回報；每組1call，raw保留原1254尺寸與alpha。"},
            "note": "SE/F03單格部件；一組一次、共兩次。只展示失敗完整來源與底稿，沒有新人物或新動畫。",
            "directions": {"SE": {"status": "FAIL_SOURCE_SCALE", "playback_allowed": False,
                "sequence_label": "單格完整來源／未採用，未製作連播", "note": "不得把來源圖當最終人物成果。", "frames": [frame]}}}
        catalog["versions"].append(entry)
    with (BASE / "checks/catalog-before-R022.json").open("xb") as stream:
        stream.write(before)
    catalog_path.write_bytes((json.dumps(catalog, ensure_ascii=False, indent=2) + "\n").encode())
    print(json.dumps({"new_source_entries": 2, "new_final_character_frames": 0, "new_animations": 0}))


if __name__ == "__main__":
    main()
