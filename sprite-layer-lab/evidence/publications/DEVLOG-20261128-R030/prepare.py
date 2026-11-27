"""L041: an actual arm-source improvement that still does not clear uncertainty."""
from pathlib import Path
import hashlib
import json
import shutil

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
read = lambda p: json.loads(p.read_text("utf-8-sig"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def main():
    trial = APP / "evidence/experiments/R030"
    outcome = read(trial / "outcome.json")
    assert outcome["image_calls"] == 2 and outcome["source_scale_unknown"] == 1 and outcome["source_proxy_supported"] == 0
    assert (trial / "checkpoints/C001/inventory.json").is_file(), "Freeze reviewed research before sourcing journal"
    series = read(APP / "devlogs/series.json")
    assert max(int(s["post_id"][1:]) for s in series["entries"]) == 40
    title = "手臂接近導引，為何仍是未知"
    folder = APP / "devlogs" / ("L041_" + title)
    metadata = APP / "evidence/publications/LAYER-SERIES/posts/L041"
    assert not folder.exists() and not metadata.exists(), "Never overwrite author drafts"
    folder.mkdir(); metadata.mkdir()
    for name in ("assets", "checks", "reviews", "sources"):
        (BASE / name).mkdir(exist_ok=True)
    crop = (340, 300, 740, 850)
    contract = read(trial / "contracts/trial-v1.json")
    guide = Image.open(trial / "inputs/01-A-target1024.png").convert("RGBA")
    panels = [("3D 導引／非成品", guide)]
    asset_rows = []
    for group in "AB":
        raw = trial / "attempts" / f"R030-SE-F03-ARM_HAND-{group}-A01/raw.png"
        im = Image.open(raw).convert("RGBA"); mapping = contract["coordinate_mapping"][group]
        canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
        canvas.paste(im.resize((mapping["side"], mapping["side"]), Image.Resampling.NEAREST), tuple(mapping["origin"]))
        panels.append((group + (" 全畫布／失敗" if group == "A" else " 固定近景／未知"), canvas))
        asset_rows.append({"source": raw.relative_to(APP).as_posix(), "sha256": sha(raw), "fixed_inverse": mapping, "common_reading_crop": list(crop), "measurement_or_fit": False})
    board = Image.new("RGBA", (990, 500), "#eef2ef"); draw = ImageDraw.Draw(board)
    font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 20)
    for i, (label, im) in enumerate(panels):
        bg = Image.new("RGBA", im.size, "#007f7f"); bg.alpha_composite(im)
        detail = bg.crop(crop)
        if i: detail.save(BASE / "assets" / ("AB"[i-1] + "-canonical-detail.png"))
        board.alpha_composite(detail.resize((312, 429), Image.Resampling.NEAREST), (i*330+9, 40))
        draw.text((i*330+9, 10), label, font=font, fill="#203e43")
    draw.text((12, 475), "共同 1024 場景、同倍率閱讀裁窗；沒有依原圖外框配準。", font=font, fill="#203e43")
    board.save(BASE / "assets/canonical-triptych.png")
    for src, name in [(trial / "previews/actual-guide-viewports.png", "actual-inputs.png"), (trial / "previews/guide-and-arm-viewports.png", "actual-source-pair.png")]:
        shutil.copyfile(src, BASE / "assets" / name)
    save(BASE / "asset-receipt.json", {"status": "REAL_RESEARCH_DISPLAYS", "sources": asset_rows, "driver_sha256": sha(Path(__file__)), "new_image_calls": 0, "display_only": True})
    theme = series["theme"]; heading = "【" + theme + "】"
    facebook = heading + "\n\n" + title + "\n\n" + """前一輪，完整武器用固定近景底圖，得到一張尺寸與位置檢查有支持的來源。接著回到手臂：同樣的做法，能不能讓連續的上臂、前臂和手掌也接近導引？

這次仍是東南方向、舉劍過頭的同一格。手臂與手掌一起生成，先不拆出新的手腕接縫。A看完整畫布，B看事前選好的192×192近景；完整臂手的3,296個非透明像素都保留，灰色身體參考約留下36%。材質和右手包握參考相同，各產一次，沒有看回圖再改窗或改提示詞。

原圖按固定倍率和原點換回同一張1024場景，沿用原判準。A的袖根到肘投影長度是191.54，導引49.55，仍太長。B則是54.06，袖根與肘的位置也都在原容差內。只看這幾個數字，感覺已經很接近了。

但肘被衣袖蓋住，圖上能定位的是一段轉彎與擠褶，實際關節中心看不見。Astra把標點的估計誤差一起留下後，B的長度範圍是48.55到59.58；原允許範圍是42.12到56.99，仍跨過上限。這張因此記未知，沒有把中間的54.06單獨拿出來當通過。

手掌另外看。兩張的掌側、拇指對握與四指內收，支持右手閉握；前臂、腕口到掌根也能連續追蹤。這些是有幫助的觀察，但拳內沒有可獨立定位的握軸，也還沒和另一張劍實際組合。掌中心不能拿來補成握柄中心，衣料與皮膚的交界也不是腕骨真值。

透明圖的顯示還有一個小插曲。直接看A原圖時，周圍出現灰彩雜塊；正常疊到淺色、深藍和青綠底，卻未見同樣現象。所看的輪廓與原生局部也未見連續暈帶。我們保留原RGBA，沒有看到透明像素的RGB很怪，就整批刪除。這仍只限於所查視圖，沒有宣稱所有邊緣都乾淨。

這輪2次產圖、2張完整臂手來源：一張尺度失敗，一張未知，沒有來源進入試組，0新人物、0新動畫，也沒有使用者美術接受。程式檢查與Astra看的是同兩張圖，不能相加成四次失敗；右手形態有支持，也不等於整個零件已可採用。

目前能說的是：這一對裡，固定近景的位置和名目比例比較接近。它也一起改了部件占比、取樣與灰色身體上下文，每組只有一次，還不能推成穩定成功率。

下一步先把近景條件固定，用小量新候選看變異，不追著這張圖放寬長度門檻、縮短手臂或縮小估點半徑。把較接近、仍未知，以及真正可組合分開記，後面才知道改善發生在哪一步。
""".strip() + "\n\n#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent"
    threads = ["1/3 " + heading + "\n\n" + title + "\n\n前輪完整武器近景有一張尺寸代理支持，這輪回到連續臂手。A全畫布、B事前192近景，各產一次；完整3,296個臂手像素都保留，B灰身體約留36%。不看回圖再改窗，回圖按事前倍率與原點換回同一1024場景。",
        "2/3 導引上臂投影49.55，A是191.54失敗；B是54.06，袖根和肘位置也通過。但衣袖遮住肘中心，計入估點誤差後，B長度48.55–59.58跨原上限56.99，仍記未知。兩張右手閉握與腕掌連續有可見依據，拳內握軸卻看不清；掌中心不能補成握柄中心。",
        "3/3 兩call／兩臂手來源：FAIL1、UNKNOWN1，0試組／新人物／動畫。程式和Astra檢查的是同兩張，不加成四次失敗。近景這一對較接近，但每組一次、占比與上下文一起改，還不能稱穩定成功率。下一步固定條件看小量候選變異，保留原門檻和未知；較近不直接當可組合。 #精靈圖"]
    assert all(len(t) <= 420 for t in threads)
    text = facebook + "\n\n" + "═"*22 + "\nThreads：主文與依序回覆\n" + "═"*22 + "\n\n" + "\n\n".join(threads) + "\n"
    (folder / "發文內容.txt").write_bytes(b"\xef\xbb\xbf" + text.encode())
    asset = lambda name, kind="REAL_FIXED_COORDINATE_DISPLAY": {"path": (BASE / "assets" / name).relative_to(APP).as_posix(), "kind": kind}
    story = {"number": 41, "post_id": "L041", "lab_id": "layer", "series_theme": theme, "title": title, "folder": folder.relative_to(APP).as_posix(),
        "facebook": facebook, "threads": threads, "status": "draft", "production": "COPY_READY_IMAGES_PENDING", "published_platforms": [], "images": [], "concept": "layers",
        "source_job": BASE.relative_to(APP).as_posix(), "publication_authority": "evidence/publications/DEVLOG-20261126/publication-status.json",
        "problem": "完整武器近景有一張支持，連續臂手也能更接近原位置嗎？",
        "change": "A全畫布／B事前192近景，各一次；回同一1024場景比較。",
        "remaining": "位置與名目比例較近，長度仍未知；未與武器試組，0新人物／動畫。",
        "steps": [["先固定完整臂手近景", "3,296個臂手像素全留；B灰身體約留36%，上下文變化明記。"], ["兩組各產一次，再回共同畫布", "提示詞和倍率先定；不依回圖外框縮放或重新置中。"], ["中心值與估點範圍一起看", "B位置通過，長度範圍仍跨上限；不改半徑讓未知變通過。"]],
        "lesson": ["較接近，仍可能是未知。", "右手支持，接觸還要實際驗。", "固定條件看變異，再決定擴產。"],
        "evidence": [asset("actual-source-pair.png")], "problem_evidence_caption": "真實來源對照：左兩欄為共同畫布，右欄只是固定閱讀窗；非人物合成。",
        "cover_evidence": asset("canonical-triptych.png"), "cover_caption": "左導引、中A失敗、右B未知；同座標同倍率顯示，沒有按回圖配準。",
        "cover_kind": "真實臂手來源對照／尚未取得可採用來源",
        "pair_evidence": [asset("A-canonical-detail.png"), asset("B-canonical-detail.png")], "pair_labels": ["A上臂191.54／尺度失敗", "B上臂54.06／仍未知"],
        "comparison_caption": "導引49.55；B區間48.55–59.58跨原上限56.99。共同1024場景投影，非生物骨長。",
        "flow_evidence": asset("actual-inputs.png", "ACTUAL_INPUT_GUIDES_NOT_AI_ART"), "flow_caption": "事前輸入：B完整臂手與同座標局部灰身體；非生成成果。",
        "result_rows": [["來源與預算", "2call／2raw；FAIL1、UNKNOWN1，0採用。"], ["改善到哪", "B袖根、肘位置通過；長度範圍仍跨上限。"], ["手掌與連續性", "兩張AI支持右手閉握；拳內握軸仍不可觀測。"], ["仍待驗證", "0試組／新人物／動畫；固定條件候選變異待測。"]]}
    save(metadata / "post.json", story); save(BASE / "stories.json", {"id": BASE.name, "series_theme": theme, "stories": [story]})
    sources = [trial / n for n in ["outcome.json", "WORKFLOW.md", "STATISTICS.md", "ASSESSMENT.md", "contracts/trial-v1.json", "checks/geometry-report.json", "checks/guide-only-viewport-selection.json", "checks/root-inspection-order.json", "checks/final-validation.json", "reviews/astra-final-review.json", "checkpoints/C001/inventory.json", "inputs/METHOD-used.snapshot.md"]]
    for group in "AB":
        sources += [trial / "reviews" / f"astra-{group}-observations.json", trial / "attempts" / f"R030-SE-F03-ARM_HAND-{group}-A01/raw.png", trial / "checks" / f"{group}-full-artifact-path.json"]
    prior = APP / "evidence/experiments/R029/outcome.json"; sources.append(prior)
    facts = {"id": "L041-FACTS", "status": "DRAFT_PENDING_INDEPENDENT_REVIEW", "sources": [{"path": p.relative_to(ROOT).as_posix(), "sha256": sha(p)} for p in sources],
        "audience": "分圖層精靈圖製作者", "promise": "用真實臂手案例區分位置改善、名目比例接近與區間仍未知", "voice_basis": "使用者指定的layer日誌與現有作者稿格式；未額外檢索寫作資料",
        "observed": {k: outcome[k] for k in ["image_calls", "raw_images", "fixed_case_count", "source_scale_fail", "source_scale_unknown", "source_proxy_supported", "new_final_character_frames", "new_animations", "owner_accepted"]},
        "roles": {"Codex": "契約／裁窗／來源追溯／量測／工具與六卡排版", "Luna": "同一既有角色，2call，實際底層模型UNKNOWN", "Astra": "同一既有來源審查，文圖覆核待做"},
        "limits": outcome["limits"], "future_not_run": outcome["next_priority"], "publication": "DRAFT; no external posting", "new_illustration_image_calls": 0}
    save(BASE / "source-receipt.json", facts); save(metadata / "sources.json", facts)
    parent = APP / "evidence/publications/DEVLOG-20261128-R028-R029"
    shutil.copyfile(parent / "render.html", BASE / "render.html")
    code = (parent / "render-cards.mjs").read_text("utf-8").replace(parent.name, BASE.name)
    (BASE / "render-cards.mjs").write_bytes(code.encode())
    print("L041 source-grounded copy authored; six native cards pending")


if __name__ == "__main__":
    main()
