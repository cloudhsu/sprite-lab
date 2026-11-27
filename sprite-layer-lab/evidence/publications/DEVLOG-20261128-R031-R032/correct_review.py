"""Apply units/uncertainty wording and readable card counts; preserve first draft."""
from pathlib import Path
import hashlib
import json

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
read = lambda p: json.loads(p.read_text("utf-8-sig"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    stories_path = BASE / "stories.json"; data = read(stories_path); story = data["stories"][0]
    folder = APP / story["folder"]; text_path = folder / "發文內容.txt"
    metadata = APP / "evidence/publications/LAYER-SERIES/posts/L042/post.json"
    old_text = story["facebook"] + "\n\n" + "═"*22 + "\nThreads：主文與依序回覆\n" + "═"*22 + "\n\n" + "\n\n".join(story["threads"]) + "\n"
    assert text_path.read_text("utf-8-sig") == old_text, "Preserve unexpected author edits"
    history = BASE / "history/before-unit-review"; history.mkdir(parents=True)
    for src in [stories_path, metadata, text_path, BASE / "asset-receipt.json", BASE / "assets/four-landmark-calibration.png"]:
        with (history / src.name).open("xb") as stream: stream.write(src.read_bytes())
    replacements = [
        ("新兩張的袖根到肘投影是56.30、55.27，導引49.55；", "原檢查將新兩張的圖像袖根至肘彎估為56.30、55.27像素，對照導引49.55像素；"),
        ("模型裡的肩、肘中心間是49.5486，原換算可以算對。", "肩、肘的3D中心投影到同一張1024像素畫布後，相距49.5486像素，原換算可以算對。"),
        ("下緣到灰藍交界則是64.91。", "下緣到灰藍交界則是64.91像素。"),
        ("解釋手臂為何偏長。", "解釋為何圖像袖根至肘彎的估計值高於導引。")]
    for old, new in replacements:
        assert story["facebook"].count(old) == 1, old
        story["facebook"] = story["facebook"].replace(old, new)
    old = "設計肩肘中心間49.5486，原換算及已存PNG標記取回都通過。"
    new = "肩、肘的3D中心投影到同一張1024像素畫布後，相距49.5486像素；原換算及已存PNG標記取回都通過。"
    assert story["threads"][1].count(old) == 1
    story["threads"][1] = story["threads"][1].replace(old, new).replace("是64.91，端點語意", "是64.91像素，端點語意")
    assert all(len(t) <= 420 for t in story["threads"])
    story["comparison_caption"] = "同一導引、同裁窗。共同1024畫布上的中心距49.55像素控制通過；舊人物關節仍未被獨立觀測或驗收。"
    story["flow_caption"] = "512 × 512 畫布：肩端面覆蓋 107 個採樣點，可見 0 個；紫色為被遮投影，非人物貼圖。"
    story["steps"][2][1] = "107個端面投影採樣全遮；64.91像素是另一對特徵，不套關節門檻。"
    story["result_rows"][0] = ["這兩輪", "R031兩臂手來源皆未知；R032校準未產圖。"]
    story["result_rows"][2] = ["已知控制", "投影中心距49.55像素；換算與PNG取回通過。"]
    image_path = BASE / "assets/four-landmark-calibration.png"
    image = Image.open(image_path).convert("RGBA"); before = np.asarray(image).copy()
    draw = ImageDraw.Draw(image); draw.rectangle((0, 770, 899, 879), fill="#007f7f")
    draw.text((20, 783), "中心間49.55／可見特徵間64.91像素", font=ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 30), fill="white")
    draw.text((20, 829), "同一1024像素畫布；不同端點未互相替代。", font=ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 26), fill="white")
    assert np.array_equal(before[:770], np.asarray(image)[:770]), "Guide/marker data region must not change"
    image.save(image_path)
    text = story["facebook"] + "\n\n" + "═"*22 + "\nThreads：主文與依序回覆\n" + "═"*22 + "\n\n" + "\n\n".join(story["threads"]) + "\n"
    text_path.write_bytes(b"\xef\xbb\xbf" + text.encode())
    data["stories"] = [story]
    for path, value in [(stories_path, data), (metadata, story)]:
        path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode())
    receipt = {"status": "ASTRA_UNIT_AND_READABILITY_CORRECTIONS_APPLIED", "source": "Actual existing Astra six-card/copy review", "driver_sha256": sha(Path(__file__)),
        "changes": ["Projected1024pixel distance explicit, not3D bone length", "Unknown point-estimate wording replaces arm-too-long assertion", "Separate512x512canvas/107samples/0visible", "Plain R031/R032 counts oncard5", "Units on cover asset andcomparisoncaption"],
        "guide_marker_data_pixels_changed": 0, "only_asset_caption_strip_changed": [0, 770, 900, 880], "research_source_hashes_or_values_changed": False,
        "first_draft_preserved": "history/before-unit-review", "new_image_calls": 0}
    with (BASE / "reviews/unit-review-correction.json").open("x", encoding="utf-8") as stream:
        json.dump(receipt, stream, indent=2); stream.write("\n")
    asset_receipt = read(BASE / "asset-receipt.json"); asset_receipt["caption_amendment"] = "reviews/unit-review-correction.json"
    (BASE / "asset-receipt.json").write_bytes((json.dumps(asset_receipt, ensure_ascii=False, indent=2) + "\n").encode())
    print("L042 units and readability corrected; raw/model/reference geometry untouched")


if __name__ == "__main__":
    main()
