"""Label real calibration displays and register one guide-only viewer entry."""
from pathlib import Path
import hashlib
import json
import sys

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
read = lambda p: json.loads(p.read_text("utf-8"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rel = lambda p: "../" + p.relative_to(APP).as_posix()


def main():
    report = read(BASE / "checks/calibration-report.json")
    contract = read(BASE / "contracts/trial-v1.json")
    mapping = contract["guide_mapping"]
    font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 20)
    small = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 17)
    source = Image.open(BASE / "inputs/unmarked-near192-to1024.png").convert("RGBA")
    diagram = Image.new("RGBA", (1024, 1140), "#007f7f"); diagram.alpha_composite(source, (0, 92))
    draw = ImageDraw.Draw(diagram)
    draw.text((20, 12), "同一未改導引：中心標記與可見邊界是不同量點／僅診斷", font=font, fill="white")
    request = lambda xy: [(p+.5-o)*1024/mapping["side"]-.5 for p, o in zip(xy, mapping["origin"])]
    styles = [("Rshoulder", "3D shoulder center", "#ff4040"), ("Relbow", "3D elbow center", "#3fff60")]
    for name, label, color in styles:
        xy = report["coordinate_convention"][name]["center_index1024"]; x, y = request(xy); y += 92
        draw.ellipse((x-5, y-5, x+5, y+5), fill=color)
        draw.text((x-180, y+12) if name == "Relbow" else (x+16, y-22), label, font=small, fill="white")
    for name, label, color in [("lower_rim_visible", "visible lower rim", "#ffbb30"), ("elbow_transition_visible", "visible material transition", "#58deff")]:
        point = report["optional_distinct_visible_features"][name]
        if point["xy"] is None:
            continue
        x, y = request(point["xy"]); y += 92; r = max(3, point["radius"]*1024/192)
        draw.rectangle((x-3, y-3, x+3, y+3), outline=color, width=2)
        draw.ellipse((x-r, y-r, x+r, y+r), outline=color, width=1)
        draw.text((x+30, y-45) if name == "elbow_transition_visible" else (x+30, y+8), label, font=small, fill="white")
    draw.text((20, 1076), "中心間49.55；兩個可見特徵間64.91。端點不同，未套相同長度門檻。", font=font, fill="white")
    diagram.save(BASE / "previews/center-versus-visible-features.png")
    surface = Image.new("RGBA", (1024, 1170), "#007f7f")
    surface.alpha_composite(Image.open(BASE / "previews/cap-surface-visibility.png").convert("RGBA"), (0, 105))
    draw = ImageDraw.Draw(surface)
    draw.text((20, 12), "肩端面可見性／實際三角形深度比較，非人物成果", font=font, fill="white")
    draw.text((20, 47), "紫色：被上臂表面遮住的端面投影；綠色：可見端面（本格0）。", font=font, fill="white")
    cap = report["known_geometry"]["cap_visibility"]
    draw.text((20, 1132), f"512原生採樣：投影{cap['projected_cap_samples512']}，可見{cap['visible_or_equal_depth_cap_samples512']}；紫色為診斷疊色。", font=font, fill="white")
    surface.save(BASE / "previews/cap-surface-visibility-labeled.png")
    if "--previews-only" in sys.argv:
        print("Calibration labels refreshed; no catalog or mathematical result changes")
        return
    catalog_path = APP / "viewer/catalog.json"; before = catalog_path.read_bytes(); catalog = json.loads(before)
    assert not any(v["id"] == "R032-GUIDE" for v in catalog["versions"])
    diagnostics = [("points", "中心與可見邊界／不同語意，不替換主點", BASE / "previews/center-versus-visible-features.png"),
        ("markers", "已知中心標記控制／非圖像解剖觀測", BASE / "previews/marked-control.png"),
        ("visibility", "肩端面投影107、可見0／紫色不是人物貼圖", BASE / "previews/cap-surface-visibility-labeled.png"),
        ("canonical", "原共同1024導引／未改動、非人物成果", BASE / "inputs/unmarked-canonical1024.png")]
    links = [("逐步校準流程", BASE / "WORKFLOW.md"), ("事前契約", BASE / "contracts/trial-v1.json"), ("未標記原生觀測", BASE / "reviews/astra-unmarked-observations.json"),
        ("觀測鎖定順序", BASE / "checks/observation-lock.json"), ("精確控制與可見性結果", BASE / "checks/calibration-report.json"), ("統計與範圍", BASE / "STATISTICS.md")]
    note = "零產圖校準：未標記主點不可觀測；已知標記控制通過。沒有把舊來源改判通過，也沒有新人物。"
    frame = {"id": "F03", "phase": "SE舉劍過頭／定位量點校準", "duration_ms": 140, "image": rel(BASE / "inputs/unmarked-near192-to1024.png"),
        "source_only": True, "primary_label": "量點校準導引／非AI人物成果", "verdict": "UNKNOWN_UNOBSERVABLE_PRIMARY_POINTS", "note": note,
        "layers": [{"id": "GUIDE_ONLY", "label": "既有未標記導引／不是正式2D圖層", "image": rel(BASE / "inputs/unmarked-near192-to1024.png"), "sha256": sha(BASE / "inputs/unmarked-near192-to1024.png")}],
        "diagnostics": [{"id": "R032-" + key, "label": label, "image": rel(path)} for key, label, path in diagnostics], "sources": [{"label": label, "path": rel(path)} for label, path in links]}
    catalog["versions"].append({"id": "R032-GUIDE", "label": "R032 · 零產圖量點校準", "artifact_kind": "CALIBRATION_GUIDE_NOT_MODEL_SOURCE", "status": "GUIDE_ONLY_CALIBRATION",
        "review_ready": False, "owner_acceptance": "NOT_REVIEWED", "record": rel(BASE / "WORKFLOW.md"), "models": {"orchestrator": "root／Python與既有Astra觀測", "tool": "OFFLINE_GEOMETRY_CALIBRATION", "image_model": None, "note": "image_gen未呼叫；非人物或動畫驗收。"},
        "note": note, "directions": {"SE": {"status": "CALIBRATION_ONLY", "playback_allowed": False, "sequence_label": "單格導引校準／0新動畫", "frames": [frame]}}})
    with (BASE / "checks/catalog-before-R032.json").open("xb") as stream: stream.write(before)
    catalog_path.write_bytes((json.dumps(catalog, ensure_ascii=False, indent=2) + "\n").encode())
    print("One guide-only R032 entry registered; zero new model sources, final frames or animation")


if __name__ == "__main__":
    main()
