"""Real comparison panels and one shared-viewer diagnostic entry."""
from pathlib import Path
import hashlib
import json

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
read = lambda p: json.loads(p.read_text("utf-8-sig"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rel = lambda p: "../"+p.relative_to(APP).as_posix()


def panel(names, labels, output, title, footers, crop, scale):
    width = len(names)*(int((crop[2]-crop[0])*scale)+25)+25
    body_height = int((crop[3]-crop[1])*scale)
    image = Image.new("RGBA", (max(width, 1000), body_height+220), "#edf2ef")
    draw = ImageDraw.Draw(image); font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 22)
    draw.text((20, 12), title, font=font, fill="#203e43")
    for i, (path, label) in enumerate(zip(names, labels)):
        source = Image.open(path).convert("RGBA"); bg = Image.new("RGBA", source.size, "#007f7f"); bg.alpha_composite(source)
        x = 25+i*(int((crop[2]-crop[0])*scale)+25)
        draw.text((x, 52), label, font=font, fill="#203e43")
        image.alpha_composite(bg.crop(crop).resize((int((crop[2]-crop[0])*scale), body_height), Image.Resampling.NEAREST), (x, 90))
    for i, line in enumerate(footers):
        draw.text((20, body_height+112+i*34), line, font=font, fill="#203e43")
    assert not output.exists(); image.save(output)


def main():
    report = read(BASE / "checks/occlusion-report.json")
    assert report["target_status"] == "DIAGNOSTIC_ONLY_UNKNOWN_DEPTH"
    crop = [400, 288, 544, 432]
    panel([BASE / "inputs/baseline-hand-front.png", BASE / "previews/nominal-three-layer-diagnostic.png"],
        ["原兩層：完整手在前", "三層假設：後部→原劍→前指核心"],
        BASE / "previews/target-comparison-reading.png", "同完整手與劍／固定原座標；只比較前指核心遮罩",
        ["同一144×144裁窗、4×顯示；未移位或按外框fit。", "核心外仍可能有前指；補集不是已知後掌。原比例與實際握持仍UNKNOWN。"], crop, 4)
    panel([BASE / "previews" / (name+"-three-layer-diagnostic.png") for name in ["inner", "nominal", "outer"]],
        ["核心內縮4native px", "原觀測核心", "核心外擴4native px"],
        BASE / "previews/boundary-sensitivity-reading.png", "邊界敏感性／同一份觀測的三情境，非三張新圖",
        ["共同144×144裁窗、3×顯示；三種都保留，不挑好看的一張改判。", "改變的只是局部顯示順序；沒有完整掌後深度真值。"], crop, 3)
    control = report["reference_control"]
    panel([BASE / "previews/reference-correct.png", BASE / "previews/reference-wrong-order.png"],
        ["依已知層序遮住控制條", "刻意錯序：控制條蓋指腹"],
        BASE / "previews/control-reading.png", "參照自身的已知重疊控制／紫色是診斷設計，不是原劍",
        [f"實際重疊 {control['actual_overlap_pixels']} px；反序可見差異 {control['actual_mutant_difference_pixels']} px。",
         f"獨立公式最大誤差 {control['positive_independent_formula_max_LSB_error']} LSB；原alpha保留，非人物正確認證。"], [90, 100, 380, 450], 1.5)
    with (BASE / "checks/display-receipt.json").open("x", encoding="utf-8") as stream:
        json.dump({"target_common_crop": crop, "target_pair_scale": 4, "target_sensitivity_scale": 3,
            "reference_crop": [90,100,380,450], "reference_scale": 1.5, "all_display_only": True,
            "source_fit_or_measurement": False, "font_sha256": sha(Path("C:/Windows/Fonts/msjh.ttc"))}, stream, indent=2); stream.write("\n")
    catalog_path = APP / "viewer/catalog.json"; before = catalog_path.read_bytes(); catalog = json.loads(before)
    assert not any(v["id"] == "R035-DIAG" for v in catalog["versions"])
    diagnostics = [("compare", "整手在前與前指核心拆分／真實對照", BASE / "previews/target-comparison-reading.png"),
        ("sensitivity", "內縮／原核心／外擴／同一觀測", BASE / "previews/boundary-sensitivity-reading.png"),
        ("control", "已知重疊正序／刻意反序控制", BASE / "previews/control-reading.png"),
        ("hand-front", "原完整手在前／R033 byte保留", BASE / "inputs/baseline-hand-front.png"),
        ("weapon-front", "原完整劍在前／R033 byte保留", BASE / "inputs/baseline-weapon-front.png"),
        ("inner", "內縮核心三層假設", BASE / "previews/inner-three-layer-diagnostic.png"),
        ("outer", "外擴核心三層假設", BASE / "previews/outer-three-layer-diagnostic.png"),
        ("reference-core", "來源alpha大於0的指腹核心／二值遮罩255不是來源alpha255", BASE / "masks/reference-opaque-core-mask.png"),
        ("mask", "原生前指核心遮罩／不是完整前景物件", BASE / "masks/nominal-front-core-native.png")]
    sources = ["WORKFLOW.md", "STATISTICS.md", "checks/occlusion-report.json", "contracts/trial-v1.json", "reviews/astra-visible-core-observations.json"]
    frame = {"id": "F03", "duration_ms": 140, "phase": "可見前指核心分割／局部層序假設",
        "image": rel(BASE / "previews/nominal-three-layer-diagnostic.png"), "source_only": True,
        "primary_label": "前指核心拆分診斷／非正式人物合成", "verdict": "UNKNOWN_DEPTH_PARTITION",
        "note": "已知控制只支持計算；前指核心不等於完整遮擋輪廓，舊比例及握軸UNKNOWN不改。",
        "layers": [{"id": key, "label": label, "image": rel(path), "sha256": sha(path)} for key, label, path in [
            ("BACK_HYPOTHESIS", "核心補集／不是已證後掌", BASE / "layers/nominal-back-canonical.png"),
            ("COMPLETE_WEAPON", "同一完整劍／原座標", BASE / "inputs/weapon-canonical.png"),
            ("FRONT_CORE", "可見前指核心／不是完整前指遮罩", BASE / "layers/nominal-front-canonical.png")]],
        "diagnostics": [{"id": "R035-"+key, "label": label, "image": rel(path)} for key, label, path in diagnostics],
        "sources": [{"label": name, "path": rel(BASE / name)} for name in sources]}
    catalog["versions"].append({"id": "R035-DIAG", "label": "R035 · 前指核心拆分與透明度控制／未採用",
        "artifact_kind": "VISIBLE_CORE_PARTITION_DIAGNOSTIC", "status": "EXPERIMENTAL_DIAGNOSTIC", "review_ready": False,
        "owner_acceptance": "NOT_REVIEWED", "record": rel(BASE / "WORKFLOW.md"),
        "models": {"tool": "OFFLINE_ALPHA_COMPOSITOR_CONTROL", "image_model": None, "note": "0新產圖；原RGBA與完整武器保留，非人物或動畫接受。"},
        "directions": {"SE": {"status": "DIAGNOSTIC_ONLY", "playback_allowed": False, "frames": [frame]}}})
    with (BASE / "checks/catalog-before-R035.json").open("xb") as stream: stream.write(before)
    catalog_path.write_bytes((json.dumps(catalog, ensure_ascii=False, indent=2)+"\n").replace("\n", "\r\n").encode())
    print("One R035 diagnostic in shared viewer; all three uncertainty scenarios retained")


if __name__ == "__main__":
    main()
