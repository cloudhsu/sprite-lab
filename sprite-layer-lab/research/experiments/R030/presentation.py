"""Source-only arm/hand inspection in the existing viewer; no assembly."""
from pathlib import Path
import hashlib
import json

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
read = lambda p: json.loads(p.read_text("utf-8"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rel = lambda p: "../" + p.relative_to(APP).as_posix()


def point_preview(row, contract, raw):
    mapping = row["coordinate_mapping"]
    sample = Image.open(raw).convert("RGBA").resize((mapping["side"], mapping["side"]), Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0)); canvas.paste(sample, tuple(mapping["origin"]))
    display = Image.new("RGBA", canvas.size, "#007f7f"); display.alpha_composite(canvas)
    draw = ImageDraw.Draw(display); font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 14)
    for name, target in [("sleeve_root", "Rshoulder"), ("elbow", "Relbow")]:
        x, y = contract["geometry"]["target_points"][target]
        draw.line((x-5, y, x+5, y), fill="white", width=1); draw.line((x, y-5, x, y+5), fill="white", width=1)
    for name, color in [("sleeve_root", "#ff9f1a"), ("elbow", "#ff40d0"), ("wrist_mouth", "#5fff70"), ("palm_center", "#5edcff"), ("grasp_axis_observed", "#fff25a")]:
        point = row["points"][name]
        if point["xy"] is None:
            continue
        x, y = point["xy"]; radius = max(point["radius"], 1)
        draw.ellipse((x-radius, y-radius, x+radius, y+radius), outline=color, width=1)
        draw.text((x+radius+4, y-8), name, font=font, fill=color)
    draw.text((15, 20), "White crosses: guide root/elbow. Color circles: observed proxies; display radius >=1px.", font=font, fill="white")
    draw.text((15, 44), "Unobservable points omitted. No anatomical wrist target; no source fit or assembly.", font=font, fill="white")
    return display


def main():
    report = read(BASE / "checks/geometry-report.json"); contract = read(BASE / "contracts/trial-v1.json")
    catalog_path = APP / "viewer/catalog.json"; before = catalog_path.read_bytes(); catalog = json.loads(before)
    assert not any(v["id"].startswith("R030-") for v in catalog["versions"])
    for group, row in report["groups"].items():
        job = BASE / "attempts" / f"R030-SE-F03-ARM_HAND-{group}-A01"; raw = job / "raw.png"
        assert sha(raw) == row["raw_sha256"]
        dest = BASE / "previews" / (group + "-actual-points-canonical.png")
        assert not dest.exists(); point_preview(row, contract, raw).save(dest)
        upper = row["lengths"]["shoulder_to_elbow_proxy"]
        number = lambda n: "UNKNOWN" if n is None else f"{n:.2f}"
        note = f"袖根至肘投影 {number(upper['value'])}／導引 {upper['expected']:.2f}；{row['scale_verdict']}；{row['handedness_status']}。只有臂手來源；未與武器接合。"
        diagnostics = [
            ("guides", "A／B 實際底圖與部分灰上下文／非AI成果", BASE / "previews/actual-guide-viewports.png"),
            ("pair", "共同畫布導引與來源／右側只取固定閱讀窗", BASE / "previews/guide-and-arm-viewports.png"),
            ("target", "本組完整臂手導引／非人物成果", BASE / "inputs" / f"01-{group}-target1024.png"),
            ("points", "實際代理點／白十字只標袖根與肘的導引", dest),
            ("backgrounds", "原生raw三底／未清理alpha", BASE / "previews" / f"{group}-raw-three-backgrounds.png"),
            ("material", "參考2材質／非比例與姿勢", BASE / "inputs/02-material-only.png"),
            ("handref", "參考3右手拓樸用途／不複製劍、比例或視角", BASE / "inputs/03-original-grip.png"),
            ("context", "參考4灰身體／不輸出其像素", BASE / "inputs" / f"04-{group}-body1024.png")]
        links = [("逐步流程", BASE / "WORKFLOW.md"), ("執行契約 v1", BASE / "contracts/trial-v1.json"), ("實際封包", job / "tool-packet.json"),
            ("實際執行映射與模型", job / "selected-execution-evidence.json"), ("原生觀測", BASE / "reviews" / f"astra-{group}-observations.json"),
            ("投影代理與來源檢查", BASE / "checks/geometry-report.json"), ("結果統計", BASE / "STATISTICS.md")]
        frame = {"id": "F03", "phase": "舉劍過頭／連續臂手來源試驗", "duration_ms": 140, "image": rel(raw), "source_only": True,
            "primary_label": "原生完整臂手／固定視窗來源，非人物合成", "verdict": row["source_verdict_from_review"], "note": note,
            "layers": [{"id": "ARM_HAND", "label": "完整臂手原圖／無武器", "image": rel(raw), "sha256": sha(raw)}],
            "diagnostics": [{"id": "R030-" + key, "label": label, "image": rel(p)} for key, label, p in diagnostics],
            "sources": [{"label": label, "path": rel(p)} for label, p in links]}
        catalog["versions"].append({"id": "R030-" + group, "label": "R030 " + group + (" · 全畫布連續臂手" if group == "A" else " · 固定192連續臂手"),
            "artifact_kind": "MODEL_COMPONENT_SOURCE", "status": "SOURCE_TRIAL_NOT_CHARACTER", "review_ready": False, "owner_acceptance": "NOT_REVIEWED", "record": rel(BASE / "WORKFLOW.md"),
            "models": {"orchestrator": "gpt-6-luna（實際turn配置）", "tool": "image_gen__imagegen", "image_model": None, "note": "底層模型UNKNOWN；來源與人物成果分開計。"},
            "note": note, "directions": {"SE": {"status": row["source_verdict_from_review"], "playback_allowed": False, "sequence_label": "單格臂手來源／無新動畫", "frames": [frame]}}})
    with (BASE / "checks/catalog-before-R030.json").open("xb") as stream: stream.write(before)
    catalog_path.write_bytes((json.dumps(catalog, ensure_ascii=False, indent=2) + "\n").encode())
    with (BASE / "checks/catalog-R030.json").open("x", encoding="utf-8") as stream:
        json.dump({"status": "PASS", "versions_added": 2, "new_final_frames": 0, "catalog_sha256": sha(catalog_path)}, stream, indent=2); stream.write("\n")
    print("R030 sources and diagnostics added; no assembly or playback")


if __name__ == "__main__":
    main()
