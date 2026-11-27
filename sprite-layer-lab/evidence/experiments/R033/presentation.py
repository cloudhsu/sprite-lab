"""Display the two fixed-source pair diagnostics in the existing viewer."""
from pathlib import Path
import hashlib
import json

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
read = lambda p: json.loads(p.read_text("utf-8-sig"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rel = lambda p: "../" + p.relative_to(APP).as_posix()


def main():
    report = read(BASE / "checks/contact-report.json")
    font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 24)
    small = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 20)
    # Common reading crop, never used to register or decide contact.
    crop = [400, 288, 544, 432]
    orders = ["weapon_then_complete_arm", "complete_arm_then_weapon"]
    for group in "AB":
        panel = Image.new("RGBA", (1200, 850), "#edf2ef")
        draw = ImageDraw.Draw(panel)
        draw.text((20, 16), f"R033 {group}：同原座標的完整部件疊序診斷／不是正式人物", font=font, fill="#203e43")
        for i, (order, label) in enumerate(zip(orders, ["劍先、完整臂手後", "完整臂手先、劍後"])):
            im = Image.open(BASE / "previews" / f"{group}-{order}.png").convert("RGBA")
            bg = Image.new("RGBA", im.size, "#007f7f")
            bg.alpha_composite(im)
            panel.alpha_composite(bg.crop(crop).resize((576, 576), Image.Resampling.NEAREST), (12+600*i, 100))
            draw.text((20+600*i, 60), label, font=font, fill="#203e43")
        draw.text((20, 706), "共同讀圖裁窗 [400,288,544,432)，同倍率4×；量測仍用未裁1024座標。", font=small, fill="#203e43")
        draw.text((20, 748), "外框交疊只能保留可能；握軸、指掌前後、穿插與肩身接合都未因此確認。", font=small, fill="#203e43")
        draw.text((20, 790), "0產圖／0正式人物／0動畫；原未知與正式試組權限不改。", font=small, fill="#203e43")
        panel.save(BASE / "previews" / f"{group}-order-reading.png")
    receipt = {"status": "DISPLAY_ONLY_COMMON_CROP", "crop_canonical_xyxy_half_open": crop, "uniform_display_scale": 4,
        "all_pairs_and_orders_same_crop": True, "used_for_measurement_or_fitting": False, "source_rgba_changed": False,
        "font_sha256": sha(Path("C:/Windows/Fonts/msjh.ttc"))}
    with (BASE / "checks/display-receipt.json").open("x", encoding="utf-8") as stream:
        json.dump(receipt, stream, indent=2)
        stream.write("\n")
    catalog_path = APP / "viewer/catalog.json"
    before = catalog_path.read_bytes()
    catalog = json.loads(before)
    assert not any(v["id"].startswith("R033-") for v in catalog["versions"])
    for group in "AB":
        note = "原座標必要外框接觸排除診斷：" + report["cases"][group]["verdict"] + "。沒有contact PASS，舊臂長UNKNOWN與採用0不改。"
        diagnostic_paths = [("orders", "共同裁窗比較兩種完整部件疊序／只供讀圖", BASE / "previews" / f"{group}-order-reading.png"),
            ("reverse", "完整臂手先、劍後／未採用的另一疊序", BASE / "previews" / f"{group}-complete_arm_then_weapon.png"),
            ("bounds", "黃手框／青完整柄框／含誤差的保守外框", BASE / "previews" / f"{group}-expanded-envelopes.png"),
            ("arm", "完整臂手／固定192映射；非正式圖層", BASE / "previews" / f"arm-{group}-fixed-canonical.png"),
            ("weapon", "完整劍／固定352映射；非正式圖層", BASE / "previews/weapon-fixed-canonical.png")]
        links = [("逐步流程", BASE / "WORKFLOW.md"), ("生效契約v2", BASE / "contracts/trial-v2.json"),
            ("原生區域觀測", BASE / "reviews/astra-region-observations.json"), ("必要外框排除結果", BASE / "checks/contact-report.json"), ("統計", BASE / "STATISTICS.md")]
        frame = {"id": "F03", "phase": "SE舉劍過頭／原座標部件接觸排除", "duration_ms": 140,
            "image": rel(BASE / "previews" / f"{group}-weapon_then_complete_arm.png"), "source_only": True,
            "primary_label": "手劍定位診斷／非正式人物合成", "verdict": report["cases"][group]["verdict"], "note": note,
            "layers": [{"id": key, "label": label, "image": rel(path), "sha256": sha(path)} for key, label, path in [
                ("COMPLETE_WEAPON_DIAGNOSTIC", "完整劍／診斷固定映射", BASE / "previews/weapon-fixed-canonical.png"),
                ("COMPLETE_ARM_DIAGNOSTIC", "完整臂手／診斷固定映射", BASE / "previews" / f"arm-{group}-fixed-canonical.png")]],
            "diagnostics": [{"id": "R033-"+key, "label": label, "image": rel(path)} for key, label, path in diagnostic_paths],
            "sources": [{"label": label, "path": rel(path)} for label, path in links]}
        catalog["versions"].append({"id": "R033-"+group, "label": "R033 · "+group+"臂手＋既有完整劍／僅接觸排除", "artifact_kind": "REGISTERED_CONTACT_DIAGNOSTIC_NOT_FINAL_CHARACTER",
            "status": "REJECT_ONLY_DIAGNOSTIC", "review_ready": False, "owner_acceptance": "NOT_REVIEWED", "record": rel(BASE / "WORKFLOW.md"),
            "models": {"orchestrator": "root／固定逆映射與既有Astra區域觀測", "tool": "OFFLINE_FIXED_REGISTRATION_DIAGNOSTIC", "image_model": None,
                "note": "本輪image_gen未呼叫；歷史圖由既有Luna產出，底層模型未公開。"}, "note": note,
            "directions": {"SE": {"status": "CONTACT_DIAGNOSTIC_ONLY", "playback_allowed": False, "sequence_label": "單格定位診斷／0新動畫", "frames": [frame]}}})
    with (BASE / "checks/catalog-before-R033.json").open("xb") as stream:
        stream.write(before)
    ending = "\r\n" if b"\r\n" in before else "\n"
    catalog_path.write_bytes((json.dumps(catalog, ensure_ascii=False, indent=2)+"\n").replace("\n", ending).encode())
    print("R033 two diagnostic entries registered; no final sprite or playback")


if __name__ == "__main__":
    main()
